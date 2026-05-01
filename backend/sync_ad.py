#!/usr/bin/env python
"""
AD 增量同步 - 定时任务入口脚本

功能：
  每天 0:00 由 Windows Task Scheduler 调用，执行 AD 用户增量同步。

使用方式：
  # 直接运行
  python sync_ad.py

  # 或在项目根目录执行
  cd backend && python sync_ad.py

Windows Task Scheduler 配置示例：
  1. 打开 "任务计划程序"
  2. 创建基本任务：
     - 名称: ADUserSync
     - 触发器: 每天 0:00
     - 操作: 启动程序
     - 程序/脚本: python
     - 参数: sync_ad.py
     - 起始于: C:\path\to\ITResrouceMgt\backend
  3. 确保使用正确的 Python 环境路径
"""

import sys
import os
import logging
from datetime import datetime

# 将项目根目录添加到 sys.path，确保可以正确导入 app 包
# 脚本位于 backend/sync_ad.py，项目根目录是 backend/
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

# ── 日志配置 ──
LOG_DIR = os.path.join(SCRIPT_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

log_filename = os.path.join(
    LOG_DIR, f"ad_sync_{datetime.now().strftime('%Y%m%d')}.log"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def main():
    """主入口：执行 AD 增量同步并输出结果"""
    logger.info("=" * 60)
    logger.info("AD 增量同步任务开始")
    logger.info("=" * 60)

    try:
        from app.services.ad_sync_service import run_sync

        # 执行同步
        stats = run_sync()

        logger.info(f"同步完成！统计结果：")
        logger.info(f"  ┌─ 新增用户:     {stats['created']}")
        logger.info(f"  ├─ 更新用户:     {stats['updated']}")
        logger.info(f"  ├─ 禁用用户:     {stats['disabled']}")
        logger.info(f"  └─ 处理出错:     {stats['errors']}")

        # 如果有错误，非零退出
        if stats["errors"] > 0:
            logger.warning("同步过程中存在错误，请查看详细日志。")
            sys.exit(1)

    except Exception as e:
        logger.error(f"同步任务异常中断: {e}", exc_info=True)
        sys.exit(1)

    logger.info("同步任务成功结束。")
    sys.exit(0)


if __name__ == "__main__":
    main()
