"""
同步日志模型（SyncLogs）

记录每次 AD 同步的执行情况，包括同步时间、状态、处理数量等。
同时用于增量同步：读取最近一次成功同步的 LastSyncTime 作为增量起点。
"""

from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class SyncLog(Base):
    """同步日志表"""
    __tablename__ = 'SyncLogs'

    SyncID = Column(Integer, primary_key=True, autoincrement=True)
    SyncType = Column(String(32), nullable=False, default='incremental')  # full / incremental
    StartTime = Column(DateTime, nullable=False, default=datetime.now)
    EndTime = Column(DateTime, nullable=True)
    IsSuccess = Column(Boolean, nullable=False, default=False)
    TotalProcessed = Column(Integer, nullable=False, default=0)
    CreatedCount = Column(Integer, nullable=False, default=0)
    UpdatedCount = Column(Integer, nullable=False, default=0)
    DisabledCount = Column(Integer, nullable=False, default=0)
    ErrorCount = Column(Integer, nullable=False, default=0)
    ErrorMessage = Column(String(1024), nullable=True)
    # 本次同步的 AD 查询起始时间（增量起点）
    LastSyncTime = Column(DateTime, nullable=True)
