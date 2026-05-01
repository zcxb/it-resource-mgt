"""
审计字段基类

提供所有模型共用的审计字段混入类（Mixin），
以及软删除查询过滤器。
"""

from datetime import datetime
from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.orm import declarative_mixin


@declarative_mixin
class AuditMixin:
    """
    审计字段混入类。
    所有业务表都应继承此类以自动获得审计字段。
    """
    CreatedBy = Column(Integer, nullable=False, default=-1)
    CreatedTime = Column(DateTime, nullable=False, default=datetime.now)
    LastModifiedBy = Column(Integer, nullable=False, default=-1)
    LastModifiedTime = Column(DateTime, nullable=False, default=datetime.now)
    DeletedBy = Column(Integer, nullable=True)
    DeletedTime = Column(DateTime, nullable=True)
