"""
型号模型（Models）

资源型号，关联制造商。
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class Model(Base, AuditMixin):
    """型号表"""
    __tablename__ = 'Models'

    ModelID = Column(Integer, primary_key=True, autoincrement=True)
    ModelName = Column(String(128), nullable=False)
    ManufacturerID = Column(Integer, nullable=False)
    Description = Column(String(256), nullable=True)
