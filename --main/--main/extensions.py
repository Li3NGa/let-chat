from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
import redis

db = SQLAlchemy()
socketio = SocketIO()
redis_client = None


def init_extensions(app):
    """初始化所有扩展"""
    # 数据库
    db.init_app(app)

    # Socket.IO
    socketio.init_app(
        app,
        cors_allowed_origins=app.config['SOCKETIO_CORS_ORIGINS'],
        message_queue=app.config['REDIS_URL'],
        async_mode=app.config['SOCKETIO_ASYNC_MODE'],
        ping_timeout=app.config['SOCKETIO_PING_TIMEOUT'],
        ping_interval=app.config['SOCKETIO_PING_INTERVAL'],
    )

    # Redis
    global redis_client
    redis_client = redis.from_url(
        app.config['REDIS_URL'],
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )

    app.logger.info('扩展初始化完成: SQLAlchemy, Socket.IO, Redis')
