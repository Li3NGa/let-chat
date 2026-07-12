import logging
from flask import Flask

from config import get_config
from extensions import init_extensions, db
from utils.logger import setup_logging

logger = logging.getLogger(__name__)


def create_app(config_name=None):
    """应用工厂函数"""
    app = Flask(__name__, instance_relative_config=True)

    # 加载配置
    if config_name:
        from config import config
        app.config.from_object(config[config_name])
    else:
        app.config.from_object(get_config())

    # 初始化日志
    setup_logging(app)

    app.logger.info('应用启动中...')

    # 初始化扩展
    init_extensions(app)

    # 注册路由
    from routes import register_routes
    register_routes(app)

    # 注册Socket.IO事件
    from events import register_socket_events
    from extensions import socketio
    register_socket_events(socketio)

    # 初始化数据库
    with app.app_context():
        from models import Message, BanRecord  # noqa: F401
        db.create_all()
        app.logger.info('数据库表初始化完成')

    app.logger.info('应用初始化完成，环境: %s', app.config.get('ENV', 'default'))

    return app
