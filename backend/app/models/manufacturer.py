"""
制造商模型（Manufacturers）

资源制造商信息。
"""

from sqlalchemy import Column, Integer, String, UniqueConstraint
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class Manufacturer(Base, AuditMixin):
    """制造商表"""
    __tablename__ = 'Manufacturers'

    ManufacturerID = Column(Integer, primary_key=True, autoincrement=True)
    ManufacturerName = Column(String(128), nullable=False)
    Description = Column(String(256), nullable=True)

    __table_args__ = (
        UniqueConstraint('ManufacturerName', name='UQ_Manufacturers_ManufacturerName'),
    )
