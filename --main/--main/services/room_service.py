import logging
from services.online_service import OnlineService

logger = logging.getLogger(__name__)


class RoomService:
    """房间服务"""

    def __init__(self, online_service: OnlineService = None):
        self.online_service = online_service or OnlineService()
        self.default_room = 'default'

    def join_room(self, room_id: str, username: str, sid: str) -> int:
        """加入房间"""
        count = self.online_service.join(room_id, username, sid)
        logger.info('用户加入房间: room=%s, user=%s, online=%d', room_id, username, count)
        return count

    def leave_room(self, room_id: str, sid: str) -> int:
        """离开房间"""
        count = self.online_service.leave(room_id, sid)
        logger.info('用户离开房间: room=%s, online=%d', room_id, count)
        return count

    def online_count(self, room_id: str) -> int:
        """获取在线人数"""
        return self.online_service.count(room_id)

    def online_users(self, room_id: str) -> list:
        """获取在线用户列表"""
        return self.online_service.get_users(room_id)

    def heartbeat(self, room_id: str, sid: str, username: str):
        """心跳续期"""
        self.online_service.heartbeat(room_id, sid, username)
