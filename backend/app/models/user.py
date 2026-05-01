"""
用户模型（Users）

用户账户信息，包含 AD 同步相关字段，支持上下级关系。
"""

from sqlalchemy import Column, Integer, String, Boolean, UniqueConstraint
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class User(Base, AuditMixin):
    """用户账户表"""
    __tablename__ = 'Users'

    UserID = Column(Integer, primary_key=True, autoincrement=True)
    ADAccount = Column(String(128), nullable=False)
    UserName = Column(String(64), nullable=False)
    DisplayName = Column(String(128), nullable=False)
    Email = Column(String(256), nullable=True)
    Department = Column(String(128), nullable=True)
    Title = Column(String(128), nullable=True)
    IsEnabled = Column(Boolean, nullable=False, default=True)
    ADManagerDN = Column(String(512), nullable=True)
    ManagerID = Column(Integer, nullable=True)
    LocalManagerID = Column(Integer, nullable=True)

    __table_args__ = (
        UniqueConstraint('ADAccount', name='UQ_Users_ADAccount'),
    )
