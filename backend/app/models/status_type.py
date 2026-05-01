"""
资源状态模型（StatusTypes）

资源状态定义（如可用、报废、维修等），含排序和默认标志。
"""

from sqlalchemy import Column, Integer, String, Boolean, UniqueConstraint
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class StatusType(Base, AuditMixin):
    """资源状态表"""
    __tablename__ = 'StatusTypes'

    StatusID = Column(Integer, primary_key=True, autoincrement=True)
    StatusName = Column(String(64), nullable=False)
    SortOrder = Column(Integer, nullable=False, default=0)
    IsDefault = Column(Boolean, nullable=False, default=False)
    Description = Column(String(256), nullable=True)

    __table_args__ = (
        UniqueConstraint('StatusName', name='UQ_StatusTypes_StatusName'),
    )
