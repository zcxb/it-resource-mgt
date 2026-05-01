"""
配置加载模块

从 .env 文件加载所有配置项，提供统一的配置访问入口。
"""

import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()


class Config:
    """应用配置类，统一管理所有配置项"""

    # ── 数据库 ──
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

    # ── LDAP / AD ──
    LDAP_SERVER: str = os.getenv("LDAP_SERVER", "ldap://localhost")
    LDAP_PORT: int = int(os.getenv("LDAP_PORT", "389"))
    LDAP_USE_SSL: bool = os.getenv("LDAP_USE_SSL", "false").lower() == "true"

    # 用于用户密码验证（登录时使用  username@domain 绑定）
    LDAP_AUTH_DOMAIN: str = os.getenv("LDAP_AUTH_DOMAIN", "")

    # 用于 AD 全量查询（拥有管理员权限的服务账号）
    LDAP_SYNC_ACCOUNT: str = os.getenv("LDAP_SYNC_ACCOUNT", "")
    LDAP_SYNC_PASSWORD: str = os.getenv("LDAP_SYNC_PASSWORD", "")

    LDAP_BASE_DN: str = os.getenv("LDAP_BASE_DN", "")
    # 查询范围：base（基对象本身）/ one（一级子对象）/ sub（整个子树）
    LDAP_SEARCH_SCOPE: str = os.getenv("LDAP_SEARCH_SCOPE", "sub")
    LDAP_USER_SEARCH_FILTER: str = os.getenv(
        "LDAP_USER_SEARCH_FILTER",
        "(&(objectClass=user)(objectCategory=person))",
    )
    LDAP_TIMEOUT: int = int(os.getenv("LDAP_TIMEOUT", "30"))


# 全局单例
settings = Config()
