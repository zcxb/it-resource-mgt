"""
资源类型模型（ResourceTypes）

资源类型树形结构，支持父子层级。
"""

from sqlalchemy import Column, Integer, String, Boolean, UniqueConstraint
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class ResourceType(Base, AuditMixin):
    """资源类型表"""
    __tablename__ = 'ResourceTypes'

    TypeID = Column(Integer, primary_key=True, autoincrement=True)
    TypeName = Column(String(128), nullable=False)
    ParentTypeID = Column(Integer, nullable=True)
    Description = Column(String(256), nullable=True)
    IsLeaf = Column(Boolean, nullable=False, default=True)

    __table_args__ = (
        UniqueConstraint('TypeName', name='UQ_ResourceTypes_TypeName'),
    )
