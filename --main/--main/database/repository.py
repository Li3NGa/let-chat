"""
数据访问层 - Repository模式
封装所有数据库操作，业务层不直接操作ORM
"""
from datetime import datetime, timezone, timedelta

from extensions import db
from models.message import Message
from models.user import BannedUser


class MessageRepository:
    """消息数据访问层"""
    
    @staticmethod
    def save(room_id, username, content, message_type="text", ip_address=None, user_agent=None):
        """保存消息"""
        message = Message(
            room_id=room_id,
            username=username,
            content=content,
            message_type=message_type,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        db.session.add(message)
        db.session.commit()
        return message
    
    @staticmethod
    def get_by_room(room_id, limit=100, before_id=None):
        """获取房间历史消息"""
        query = Message.query.filter_by(
            room_id=room_id,
            is_deleted=False
        ).order_by(Message.id.desc())
        
        if before_id:
            query = query.filter(Message.id < before_id)
        
        messages = query.limit(limit).all()
        return list(reversed(messages))
    
    @staticmethod
    def get_recent(room_id, count=50):
        """获取最近消息"""
        return MessageRepository.get_by_room(room_id, limit=count)
    
    @staticmethod
    def delete(message_id):
        """软删除消息"""
        message = Message.query.get(message_id)
        if message:
            message.is_deleted = True
            db.session.commit()
        return message
    
    @staticmethod
    def count_by_user(username, minutes=60):
        """统计用户指定时间内的消息数"""
        since = datetime.now(timezone.utc) - timedelta(minutes=minutes)
        return Message.query.filter(
            Message.username == username,
            Message.created_at >= since
        ).count()


class BanRepository:
    """封禁数据访问层"""
    
    @staticmethod
    def ban(identifier, ban_type="username", reason=None, duration_seconds=None, banned_by="system"):
        """添加封禁"""
        # 先取消已存在的同类型封禁
        existing = BannedUser.query.filter_by(
            identifier=identifier,
            is_active=True
        ).first()
        if existing:
            existing.is_active = False
        
        expires_at = None
        if duration_seconds:
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=duration_seconds)
        
        ban = BannedUser(
            identifier=identifier,
            ban_type=ban_type,
            reason=reason,
            banned_by=banned_by,
            expires_at=expires_at,
        )
        db.session.add(ban)
        db.session.commit()
        return ban
    
    @staticmethod
    def is_banned(identifier):
        """检查是否被封禁"""
        ban = BannedUser.query.filter_by(
            identifier=identifier,
            is_active=True
        ).first()
        
        if not ban:
            return False
        
        # 检查是否过期
        if ban.is_expired():
            ban.is_active = False
            db.session.commit()
            return False
        
        return True
    
    @staticmethod
    def unban(identifier):
        """解除封禁"""
        ban = BannedUser.query.filter_by(
            identifier=identifier,
            is_active=True
        ).first()
        if ban:
            ban.is_active = False
            db.session.commit()
        return ban
    
    @staticmethod
    def get_active_bans(ban_type=None):
        """获取所有有效封禁"""
        query = BannedUser.query.filter_by(is_active=True)
        if ban_type:
            query = query.filter_by(ban_type=ban_type)
        return query.all()
