"""
聊天服务
核心业务逻辑：消息处理、历史记录、内容过滤
"""
import html
from datetime import datetime, timezone

from database.repository import MessageRepository
from security.message_filter import MessageFilter


class ChatService:
    """聊天服务类"""
    
    def __init__(self):
        self.message_filter = MessageFilter()
        self.max_message_length = 500
    
    def process_message(self, room_id, username, content, ip_address=None, user_agent=None):
        """
        处理消息：验证、过滤、持久化
        
        Returns:
            tuple: (success, message_dict, error_message)
        """
        # 空消息检查
        if not content or not content.strip():
            return False, None, "消息不能为空"
        
        # 长度限制
        content = content.strip()
        if len(content) > self.max_message_length:
            content = content[:self.max_message_length]
        
        # XSS防护：HTML转义
        content = html.escape(content)
        
        # 内容过滤
        if not self.message_filter.check(content):
            return False, None, "消息包含违规内容"
        
        # 持久化存储
        try:
            message = MessageRepository.save(
                room_id=room_id,
                username=username,
                content=content,
                message_type="text",
                ip_address=ip_address,
                user_agent=user_agent,
            )
            return True, message.to_dict(), None
        except Exception as e:
            # 数据库失败时降级，仍发送消息但不持久化
            return True, {
                "username": username,
                "content": content,
                "time": datetime.now(timezone.utc).isoformat(),
                "type": "text",
            }, None
    
    def create_system_message(self, room_id, content):
        """创建系统消息"""
        return {
            "username": "系统",
            "content": content,
            "time": datetime.now(timezone.utc).isoformat(),
            "type": "system",
        }
    
    def get_history(self, room_id, limit=50, before_id=None):
        """获取历史消息"""
        try:
            messages = MessageRepository.get_by_room(room_id, limit=limit, before_id=before_id)
            return [m.to_dict() for m in messages]
        except Exception:
            return []
    
    def delete_message(self, message_id):
        """删除消息（管理员）"""
        try:
            MessageRepository.delete(message_id)
            return True
        except Exception:
            return False
