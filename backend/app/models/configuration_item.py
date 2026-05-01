"""
配置项模型（ConfigurationItems）

操作系统实例（HostName），关联硬件资源。
支持硬盘迁移场景（通过更新 ResourceID 实现）。
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, UniqueConstraint
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class ConfigurationItem(Base, AuditMixin):
    """配置项表"""
    __tablename__ = 'ConfigurationItems'

    CIID = Column(Integer, primary_key=True, autoincrement=True)
    HostName = Column(String(128), nullable=False)
    ResourceID = Column(Integer, nullable=False)
    OSVersion = Column(String(64), nullable=True)
    InstalledDate = Column(DateTime, nullable=False)
    IsCurrent = Column(Boolean, nullable=False, default=True)

    __table_args__ = (
        UniqueConstraint('HostName', name='UQ_ConfigurationItems_HostName'),
    )
