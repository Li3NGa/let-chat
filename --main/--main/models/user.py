"""
用户相关模型
包含封禁用户记录等
"""
from datetime import datetime, timezone

from extensions import db


class BannedUser(db.Model):
    """封禁用户模型"""
    __tablename__ = "banned_users"
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    identifier = db.Column(db.String(128), nullable=False, unique=True, index=True)  # 用户名或IP
    ban_type = db.Column(db.String(16), nullable=False, default="username")  # username, ip
    reason = db.Column(db.String(255), nullable=True)
    banned_by = db.Column(db.String(64), nullable=True)
    expires_at = db.Column(db.DateTime, nullable=True)  # None表示永久封禁
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    
    def is_expired(self):
        """检查是否已过期"""
        if self.expires_at is None:
            return False
        return datetime.now(timezone.utc) > self.expires_at
    
    def __repr__(self):
        return f"<BannedUser {self.identifier}>"
