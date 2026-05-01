"""
类型-属性关联模型（TypeAttributes）

资源类型与属性的多对多关联，含显示顺序和分组信息。
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class TypeAttribute(Base, AuditMixin):
    """资源类型与属性关联表"""
    __tablename__ = 'TypeAttributes'

    TypeAttributeID = Column(Integer, primary_key=True, autoincrement=True)
    TypeID = Column(Integer, nullable=False)
    AttributeID = Column(Integer, nullable=False)
    DisplayOrder = Column(Integer, nullable=False, default=0)
    GroupName = Column(String(64), nullable=True)
