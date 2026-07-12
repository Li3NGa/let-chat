"""
消息模型
存储聊天消息记录
"""
from datetime import datetime, timezone

from extensions import db


class Message(db.Model):
    """聊天消息模型"""
    __tablename__ = "messages"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    room_id = db.Column(db.String(64), nullable=False, default="default", index=True)
    username = db.Column(db.String(32), nullable=False, index=True)
    content = db.Column(db.String(1000), nullable=False)
    message_type = db.Column(db.String(16), nullable=False, default="text")  # text, system, image
    ip_address = db.Column(db.String(45), nullable=True)  # 支持IPv6
    user_agent = db.Column(db.String(255), nullable=True)
    is_deleted = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "room_id": self.room_id,
            "username": self.username,
            "content": self.content,
            "type": self.message_type,
            "time": self.created_at.isoformat(),
        }
    
    def __repr__(self):
        return f"<Message {self.id}: {self.username}>"
