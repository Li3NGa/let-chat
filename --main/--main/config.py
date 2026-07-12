"""
应用配置模块
支持多环境配置：开发、测试、生产
所有敏感配置从环境变量读取
"""
import os
from datetime import timedelta


class BaseConfig:
    """基础配置"""
    # 安全配置
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # 服务器配置
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 5000))
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///chat.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }
    
    # Redis配置
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Socket.IO配置
    SOCKETIO_MESSAGE_QUEUE = os.getenv("SOCKETIO_MESSAGE_QUEUE", None)
    
    # 聊天配置
    MAX_MESSAGE_LENGTH = int(os.getenv("MAX_MESSAGE_LENGTH", 500))
    MAX_NICKNAME_LENGTH = int(os.getenv("MAX_NICKNAME_LENGTH", 16))
    HISTORY_MESSAGE_COUNT = int(os.getenv("HISTORY_MESSAGE_COUNT", 100))
    
    # 限流配置
    MESSAGE_RATE_LIMIT = int(os.getenv("MESSAGE_RATE_LIMIT", 1))  # 每条消息间隔秒数
    MESSAGES_PER_MINUTE = int(os.getenv("MESSAGES_PER_MINUTE", 30))
    
    # 封禁配置
    BAN_DURATION = int(os.getenv("BAN_DURATION", 3600))  # 默认封禁1小时
    
    # 日志配置
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/chat.log")
    
    # 在线用户超时（秒）
    ONLINE_TIMEOUT = int(os.getenv("ONLINE_TIMEOUT", 300))
    
    # 最大房间数
    MAX_ROOMS = int(os.getenv("MAX_ROOMS", 100))
    MAX_USERS_PER_ROOM = int(os.getenv("MAX_USERS_PER_ROOM", 500))


class DevelopmentConfig(BaseConfig):
    """开发环境配置"""
    DEBUG = True
    TESTING = False


class TestingConfig(BaseConfig):
    """测试环境配置"""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(BaseConfig):
    """生产环境配置"""
    DEBUG = False
    TESTING = False
    
    # 生产环境强制从环境变量读取密钥
    SECRET_KEY = os.getenv("SECRET_KEY")
    
    # 生产环境更严格的限流
    MESSAGES_PER_MINUTE = 20


# 配置映射
config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config():
    """获取当前环境配置"""
    env = os.getenv("FLASK_ENV", "development")
    return config.get(env, config["default"])
