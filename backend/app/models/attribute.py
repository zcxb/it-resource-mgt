"""
属性模型（Attributes）

动态属性定义，描述资源可拥有的扩展属性。
"""

from sqlalchemy import Column, Integer, String, Boolean, UniqueConstraint
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class Attribute(Base, AuditMixin):
    """动态属性定义表"""
    __tablename__ = 'Attributes'

    AttributeID = Column(Integer, primary_key=True, autoincrement=True)
    AttributeName = Column(String(128), nullable=False)
    DisplayName = Column(String(128), nullable=False)
    DataType = Column(String(32), nullable=False)
    IsRequired = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        UniqueConstraint('AttributeName', name='UQ_Attributes_AttributeName'),
    )
