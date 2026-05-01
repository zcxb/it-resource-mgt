"""
AD 用户同步服务 - 全量拉取 + diff 方案

核心逻辑：
  1. 每次执行同步时，连接 AD 全量拉取指定 Base DN 下的用户
  2. 与本地 Users 表进行全量 diff：
     - AD 中有、本地没有 → 创建
     - AD 中有、本地有 → 对比字段，有变更则更新
     - AD 中没有、本地有 → 禁用（IsEnabled=False）
  3. 后续处理：解析 Manager DN → 本地 ManagerID
  4. 记录同步日志

使用配置：
  - LDAP 服务器、端口、Base DN、绑定账户等信息从 .env 读取
  - 查询范围、过滤器从 .env 读取

所需依赖：pip install ldap3 python-dotenv pyodbc sqlalchemy

注意：部署前需确保 Python 环境已安装 ODBC Driver 17 for SQL Server。
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Set

from sqlalchemy.orm import Session as SASession

from app.config import settings
from app.database import SessionLocal
from app.models.user import User
from app.models.sync_log import SyncLog

# ============================================================
# LDAP 连接与查询（基于 ldap3）
# ============================================================

# 需要从 AD 拉取的属性列表
# 说明：displayName 和 userAccountControl 是 JS 代码中没有但同步必需的自定义字段
AD_ATTRIBUTES = [
    "cn",                         # 通用名称
    "name",                       # 名称（RDN）
    "sAMAccountName",             # AD 登录名 → ADAccount
    "displayName",                # 显示名称 → DisplayName
    "mail",                       # 邮箱 → Email
    "Department",                 # 部门 → Department（AD 中首字母大写）
    "title",                      # 职位 → Title
    "manager",                    # 上级 DN → ADManagerDN
    "userAccountControl",         # 账户控制标志 → IsEnabled
    "employeeID",                 # 工号（同步时可能用到）
    "givenName",                  # 名
    "sn",                         # 姓
    "l",                          # 城市/地点
    "ou",                         # 组织单位
    "telephoneNumber",            # 电话
    "physicalDeliveryOfficeName", # 办公室
    "extensionAttribute2",        # 扩展属性 2
    "extensionAttribute5",        # 扩展属性 5
    "distinguishedName",          # 完整 DN，用于 Manager 解析
]


def _ldap_search_all_users() -> List[Dict[str, Any]]:
    """
    连接 AD 并全量拉取指定 Base DN 下的用户。

    使用 ldap3 库：
      - 根据 settings.LDAP_SEARCH_SCOPE 确定查询范围
        （base=只查 DN 本身 / one=查一级子对象 / sub=查整个子树）
      - 使用分页查询避免数据量过大
      - 返回 [{ "dn": "...", "attributes": {...} }, ...] 格式

    Returns:
        List[Dict]: AD 用户列表，每个元素含 dn 和 attributes 字段
    """
    from ldap3 import Server, Connection, ALL, SUBTREE, LEVEL, BASE

    # 映射查询范围
    scope_map = {
        "base": BASE,
        "one": LEVEL,
        "sub": SUBTREE,
    }
    search_scope = scope_map.get(settings.LDAP_SEARCH_SCOPE, SUBTREE)

    # 构建服务器连接
    server = Server(
        settings.LDAP_SERVER,
        port=settings.LDAP_PORT,
        use_ssl=settings.LDAP_USE_SSL,
        get_info=ALL,
        connect_timeout=settings.LDAP_TIMEOUT,
    )

    # 使用独立的同步服务账号（管理员权限）进行全量查询
    conn = Connection(
        server,
        user=settings.LDAP_SYNC_ACCOUNT,
        password=settings.LDAP_SYNC_PASSWORD,
        auto_bind=True,
    )

    try:
        # 执行全量查询
        conn.search(
            search_base=settings.LDAP_BASE_DN,
            search_filter=settings.LDAP_USER_SEARCH_FILTER,
            search_scope=search_scope,
            attributes=AD_ATTRIBUTES,
            time_limit=settings.LDAP_TIMEOUT,
            paged_size=1000,  # 分页，避免一次拉取数据量过大
        )

        result = []
        for entry in conn.entries:
            result.append({
                "dn": str(entry.entry_dn),
                "attributes": {attr: entry[attr].value for attr in AD_ATTRIBUTES},
            })

        # 处理分页（如果结果被分页）
        cookie = conn.result.get("controls", {}).get("1.2.840.113556.1.4.319", {}).get("value", {}).get("cookie")
        while cookie:
            conn.search(
                search_base=settings.LDAP_BASE_DN,
                search_filter=settings.LDAP_USER_SEARCH_FILTER,
                search_scope=search_scope,
                attributes=AD_ATTRIBUTES,
                time_limit=settings.LDAP_TIMEOUT,
                paged_size=1000,
                paged_cookie=cookie,
            )
            for entry in conn.entries:
                result.append({
                    "dn": str(entry.entry_dn),
                    "attributes": {attr: entry[attr].value for attr in AD_ATTRIBUTES},
                })
            cookie = conn.result.get("controls", {}).get("1.2.840.113556.1.4.319", {}).get("value", {}).get("cookie")

        return result

    finally:
        conn.unbind()


# ============================================================
# 辅助函数
# ============================================================

def _parse_user_account_control(uac_value) -> bool:
    """
    解析 userAccountControl 值，判断账户是否启用。

    AD 中 userAccountControl 是位掩码：
      - ACCOUNTDISABLE = 0x0002 (2)
    如果第 2 位为 1，说明账户被禁用。
    """
    if uac_value is None:
        return True
    return (int(uac_value) & 0x0002) == 0


def _get_ad_attr(attrs: Dict[str, Any], key: str, default: Any = "") -> Any:
    """
    安全获取 AD 属性值。
    ldap3 返回的属性如果是 None 或空，使用默认值。
    """
    value = attrs.get(key)
    if value is None:
        return default
    # 如果值是 bytes 类型，转为 string
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="ignore")
    # AD 中某些字符串字段可能返回空字符串
    if isinstance(value, str) and not value.strip():
        return default
    return value


def _map_ad_user_to_db(ad_user: Dict[str, Any]) -> Dict[str, Any]:
    """
    AD 属性映射为 User 表字段。

    AD 属性              →  User 字段
    ──────────────────────────────────────────
    sAMAccountName        →  ADAccount
    displayName           →  DisplayName
    name | cn             →  UserName（优先用 name）
    mail                  →  Email
    Department            →  Department
    title                 →  Title
    manager               →  ADManagerDN（原始 DN）
    userAccountControl    →  IsEnabled（位运算后）
    distinguishedName     →  不存储，用于 Manager 解析
    employeeID            →  暂不存储，可将来扩展
    """
    attrs = ad_user.get("attributes", {})

    return {
        "ADAccount": _get_ad_attr(attrs, "sAMAccountName"),
        "DisplayName": _get_ad_attr(attrs, "displayName", ""),
        "UserName": _get_ad_attr(attrs, "name", ""),
        "Email": _get_ad_attr(attrs, "mail", ""),
        "Department": _get_ad_attr(attrs, "Department", ""),
        "Title": _get_ad_attr(attrs, "title", ""),
        "ADManagerDN": _get_ad_attr(attrs, "manager", ""),
        "IsEnabled": _parse_user_account_control(
            _get_ad_attr(attrs, "userAccountControl", 0)
        ),
    }


def _get_ad_accounts_set(ad_users: List[Dict[str, Any]]) -> Set[str]:
    """
    从 AD 用户列表中提取所有 ADAccount 的 set，用于快速查找。
    """
    accounts = set()
    for ad_user in ad_users:
        attrs = ad_user.get("attributes", {})
        account = _get_ad_attr(attrs, "sAMAccountName")
        if account:
            accounts.add(account.lower())
    return accounts


# ============================================================
# 核心同步逻辑
# ============================================================

def sync_ad_users(db: SASession) -> Dict[str, int]:
    """
    执行 AD 用户全量同步的主函数。

    流程：
      1. 连接 AD，全量拉取 Base DN 下的所有用户
      2. 遍历 AD 用户，与本地 Users 表按 ADAccount 匹配：
         - 本地不存在 → 创建
         - 已存在 → 对比字段，有变更则更新
      3. 禁用本地存在但 AD 中已不存在的用户（IsEnabled=False）
      4. 后处理：解析 Manager DN → ManagerID
      5. 记录同步日志

    返回统计信息：{"created": N, "updated": N, "disabled": N, "errors": N}
    """
    stats = {"created": 0, "updated": 0, "disabled": 0, "errors": 0}
    sync_start_time = datetime.now()

    # ── 1. 全量拉取 AD 用户 ──
    try:
        ad_users = _ldap_search_all_users()
    except Exception as e:
        # LDAP 连接失败，记录错误日志
        _create_sync_log(
            db, sync_start_time, stats,
            is_success=False, error_message=f"LDAP 连接失败: {e}"
        )
        raise

    if not ad_users:
        _create_sync_log(
            db, sync_start_time, stats,
            is_success=True,
            error_message="AD 查询未返回任何用户"
        )
        return stats

    # ── 2. 遍历处理每个 AD 用户（创建 / 更新） ──
    for ad_user in ad_users:
        try:
            mapped = _map_ad_user_to_db(ad_user)
            ad_account = mapped["ADAccount"]
            if not ad_account:
                continue

            # 查找本地用户
            existing_user = (
                db.query(User)
                .filter(User.ADAccount == ad_account)
                .first()
            )

            if existing_user:
                # 更新已有用户（字段有变更才更新）
                if _update_user_from_ad(existing_user, mapped):
                    stats["updated"] += 1
            else:
                # 创建新用户
                new_user = User(**mapped)
                db.add(new_user)
                stats["created"] += 1

        except Exception as e:
            stats["errors"] += 1
            print(f"处理用户时出错: {ad_user.get('dn', 'unknown')} - {e}")

    db.commit()

    # ── 3. 禁用本地存在但 AD 中已不存在的用户 ──
    ad_accounts_set = _get_ad_accounts_set(ad_users)
    disabled = _disable_removed_users(db, ad_accounts_set)
    stats["disabled"] = disabled

    db.commit()

    # ── 4. 后处理：解析 Manager DN → ManagerID ──
    _resolve_all_managers(db)

    db.commit()

    # ── 5. 记录同步日志 ──
    _create_sync_log(db, sync_start_time, stats, is_success=True)

    return stats


def _update_user_from_ad(user: User, mapped: Dict[str, Any]) -> bool:
    """
    用 AD 数据更新本地用户。
    仅更新有变化的字段，返回是否有任何字段被修改。
    """
    changed = False
    for field in [
        "DisplayName", "UserName", "Email", "Department",
        "Title", "ADManagerDN", "IsEnabled",
    ]:
        new_val = mapped.get(field)
        if getattr(user, field) != new_val:
            setattr(user, field, new_val)
            changed = True

    # changed 为 True 时，SQLAlchemy 事件监听器会自动更新审计字段
    return changed


def _disable_removed_users(db: SASession, active_ad_accounts: Set[str]) -> int:
    """
    禁用本地 User 表中 IsEnabled=True 但不在 AD 中的用户。
    此类用户可能已被从 AD 中删除。
    """
    active_users = (
        db.query(User)
        .filter(User.IsEnabled == True)
        .all()
    )

    disabled_count = 0
    for user in active_users:
        if user.ADAccount.lower() not in active_ad_accounts:
            user.IsEnabled = False
            disabled_count += 1

    return disabled_count


def _resolve_all_managers(db: SASession):
    """
    后处理：根据 ADManagerDN 解析所有用户的直属上级（ManagerID）。

    实现思路：
      需要在 User 表中增加 ADDistinguishedName 字段来存储 AD 的 DN，
      然后通过 manager 的 DN 匹配本地用户的 ADDistinguishedName，
      从而获取 ManagerID。

    当前为占位实现，部署时需完善。
    """
    # TODO: 实际部署时实现 Manager 解析逻辑
    # 方案：
    #   1. 在 User 表增加 ADDistinguishedName 字段
    #   2. 同步时一并存储 distinguishedName
    #   3. 遍历 ADManagerDN 不为空的用户
    #   4. 通过 ADManagerDN 匹配 User.ADDistinguishedName
    #   5. 获取匹配用户的 UserID 设置为 ManagerID
    pass


def _create_sync_log(
    db: SASession,
    start_time: datetime,
    stats: Dict[str, int],
    is_success: bool,
    error_message: Optional[str] = None,
):
    """创建同步日志记录"""
    log = SyncLog(
        SyncType="full",
        StartTime=start_time,
        EndTime=datetime.now(),
        IsSuccess=is_success,
        TotalProcessed=stats["created"] + stats["updated"] + stats["disabled"],
        CreatedCount=stats["created"],
        UpdatedCount=stats["updated"],
        DisabledCount=stats["disabled"],
        ErrorCount=stats["errors"],
        ErrorMessage=error_message,
        LastSyncTime=datetime.now(),
    )
    db.add(log)
    db.commit()


# ============================================================
# 便捷入口
# ============================================================

def run_sync() -> Dict[str, int]:
    """
    便捷函数：创建 Session 并执行同步。
    供 sync_ad.py 入口脚本调用。
    """
    db = SessionLocal()
    try:
        stats = sync_ad_users(db)
        return stats
    except Exception as e:
        # 记录失败日志
        _create_sync_log(
            db, datetime.now(),
            {"created": 0, "updated": 0, "disabled": 0, "errors": 1},
            is_success=False, error_message=str(e)
        )
        raise
    finally:
        db.close()
