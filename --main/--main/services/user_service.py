import html
import logging
from flask import current_app

from utils.nickname import generate_nickname
from database.repository import BanRepository

logger = logging.getLogger(__name__)


class UserService:
    """用户服务"""

    def create_anonymous_user(self) -> str:
        """创建匿名用户，生成昵称"""
        return generate_nickname()

    @staticmethod
    def sanitize_nickname(name: str) -> str:
        """清理昵称：转义HTML、截断长度"""
        max_len = current_app.config.get('MAX_NICKNAME_LENGTH', 16)
        safe_name = html.escape(str(name).strip())[:max_len]
        return safe_name

    @staticmethod
    def is_banned(username: str = None, ip: str = None) -> bool:
        """检查用户是否被封禁"""
        try:
            if username and BanRepository.is_banned(username):
                return True
            if ip and BanRepository.is_banned(ip):
                return True
            return False
        except Exception as e:
            logger.error('封禁检查失败: %s', e)
            return False

    @staticmethod
    def ban_user(identifier: str, ban_type: str = 'username', reason: str = None):
        """封禁用户"""
        BanRepository.add_ban(identifier, ban_type, reason)
        logger.warning('封禁用户: %s (%s), reason: %s', identifier, ban_type, reason)

    @staticmethod
    def unban_user(identifier: str):
        """解除封禁"""
        BanRepository.remove_ban(identifier)
        logger.info('解除封禁: %s', identifier)
