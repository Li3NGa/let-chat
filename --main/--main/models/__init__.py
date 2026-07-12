"""
数据模型包
使用SQLAlchemy ORM定义所有数据模型
"""
from extensions import db

from .message import Message
from .user import BannedUser

__all__ = ["db", "Message", "BannedUser"]
