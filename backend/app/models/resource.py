"""
资源模型（Resources）

硬件资源主表，用于资产盘点。
包含动态属性（AttributesJSON）和财务相关字段。
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class Resource(Base, AuditMixin):
    """资源主表"""
    __tablename__ = 'Resources'

    ResourceID = Column(Integer, primary_key=True, autoincrement=True)
    TypeID = Column(Integer, nullable=False)
    ResourceName = Column(String(128), nullable=False)
    ManufacturerID = Column(Integer, nullable=True)
    ModelID = Column(Integer, nullable=True)
    SerialNumber = Column(String(128), nullable=True)
    StatusID = Column(Integer, nullable=False)
    AttributesJSON = Column(String, nullable=False, default='{}')
    PONumber = Column(String(64), nullable=True)
    CapitalizedDate = Column(DateTime, nullable=True)
    AssetNumber = Column(String(128), nullable=True)
    IsCapex = Column(Boolean, nullable=False, default=False)
    BAUCode = Column(String(32), nullable=True)
