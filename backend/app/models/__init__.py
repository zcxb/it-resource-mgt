"""
模型包统一导出

所有 ORM 模型在此统一导出，并注册审计字段事件监听器。
"""

from ..utils.audit import register_audit_listeners

from .user import User
from .resource_type import ResourceType
from .attribute import Attribute
from .type_attribute import TypeAttribute
from .manufacturer import Manufacturer
from .model import Model
from .status_type import StatusType
from .resource import Resource
from .resource_assignment import ResourceAssignment
from .configuration_item import ConfigurationItem
from .sync_log import SyncLog

# 注册所有模型的审计监听器
_all_models = [
    User,
    ResourceType,
    Attribute,
    TypeAttribute,
    Manufacturer,
    Model,
    StatusType,
    Resource,
    ResourceAssignment,
    ConfigurationItem,
]

for model in _all_models:
    register_audit_listeners(model)

__all__ = [
    'User',
    'ResourceType',
    'Attribute',
    'TypeAttribute',
    'Manufacturer',
    'Model',
    'StatusType',
    'Resource',
    'ResourceAssignment',
    'ConfigurationItem',
    'SyncLog',
]
