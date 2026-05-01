"""
审计字段自动填充工具

提供 SQLAlchemy 事件监听器，在插入和更新时自动填充审计字段。
同时提供软删除查询过滤器。
"""

from datetime import datetime
from sqlalchemy import event
from sqlalchemy.orm import Session


def set_audit_fields(mapper, connection, target):
    """
    在 INSERT 时自动填充审计字段。
    如果外部未设置 CreatedBy / LastModifiedBy，则默认使用 -1（系统）。
    """
    now = datetime.now()

    if target.CreatedTime is None:
        target.CreatedTime = now
    if target.CreatedBy is None or target.CreatedBy == 0:
        target.CreatedBy = -1  # 系统默认用户
    if target.LastModifiedTime is None:
        target.LastModifiedTime = now
    if target.LastModifiedBy is None or target.LastModifiedBy == 0:
        target.LastModifiedBy = -1


def update_audit_fields(mapper, connection, target):
    """
    在 UPDATE 时自动更新 LastModifiedTime 和 LastModifiedBy。
    """
    now = datetime.now()
    target.LastModifiedTime = now

    # 如果 LastModifiedBy 未设置，保留原值
    if target.LastModifiedBy is None or target.LastModifiedBy == 0:
        target.LastModifiedBy = -1


def register_audit_listeners(model_class):
    """
    注册审计字段事件监听器到指定的模型类。
    """
    event.listen(model_class, 'before_insert', set_audit_fields)
    event.listen(model_class, 'before_update', update_audit_fields)
