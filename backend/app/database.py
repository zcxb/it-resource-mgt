"""
数据库引擎和会话管理

提供 SQLAlchemy 引擎、SessionLocal 工厂及依赖注入函数。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session as SASession

from app.config import settings

# ── 创建数据库引擎 ──
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,          # 连接前健康检查
    pool_recycle=3600,           # 连接回收时间（秒）
    echo=False,                  # 生产环境关闭 SQL 日志
)

# ── Session 工厂 ──
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> SASession:
    """
    FastAPI 依赖注入：获取数据库会话。

    使用方式：
        @router.get("/users")
        def list_users(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
