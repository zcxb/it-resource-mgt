"""
资源分配模型（ResourceAssignments）

记录资源的分配与归还历史。
"""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base

from .base import AuditMixin

Base = declarative_base()


class ResourceAssignment(Base, AuditMixin):
    """资源分配记录表"""
    __tablename__ = 'ResourceAssignments'

    AssignmentID = Column(Integer, primary_key=True, autoincrement=True)
    ResourceID = Column(Integer, nullable=False)
    UserID = Column(Integer, nullable=False)
    ExpectedReturnTime = Column(DateTime, nullable=True)
    ReturnedTime = Column(DateTime, nullable=True)
    ReturnedBy = Column(Integer, nullable=True)
    AssignmentReason = Column(String(256), nullable=True)
    Notes = Column(String(512), nullable=True)
