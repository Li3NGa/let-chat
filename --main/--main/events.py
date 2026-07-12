"""
Socket.IO事件处理模块
注册所有WebSocket事件处理函数
"""
import logging

from flask import request
from flask_socketio import emit, join_room, leave_room

from services.user_service import UserService
from services.room_service import RoomService
from services.chat_service import ChatService
from services.online_service import OnlineService
from services.ban_service import BanService
from services.rate_limit_service import RateLimitService


logger = logging.getLogger(__name__)

# 服务单例
user_service = UserService()
room_service = RoomService()
chat_service = ChatService()
online_service = OnlineService(timeout=300)
ban_service = BanService()
rate_limit_service = RateLimitService(messages_per_minute=30, min_interval=1.0)


def register_socket_events(socketio, app):
    """注册所有Socket.IO事件"""
    
    @socketio.on("connect")
    def handle_connect():
        """处理连接事件"""
        try:
            ip = request.remote_addr
            
            # IP封禁检查
            if ban_service.is_banned(ip):
                logger.warning(f"Banned IP tried to connect: {ip}")
                return False  # 拒绝连接
            
            # 创建匿名用户
            username = user_service.create_anonymous_user()
            
            # 默认加入default房间
            room_id = "default"
            
            # 记录在线状态
            online_service.connect(request.sid, username, room_id)
            join_room(room_id)
            room_service.join_room(room_id, username)
            
            # 发送用户信息
            emit("user_info", {
                "username": username,
                "room_id": room_id,
            })
            
            # 发送历史消息
            history = chat_service.get_history(room_id, limit=50)
            emit("history", {"messages": history})
            
            # 广播系统消息
            system_msg = chat_service.create_system_message(room_id, f"{username} 加入了聊天室")
            emit("system_message", system_msg, room=room_id)
            
            # 广播在线人数
            emit("online_count", {
                "count": room_service.online_count(room_id),
                "room_id": room_id,
            }, room=room_id)
            
            logger.info(f"User connected: {username} from {ip}, sid={request.sid}")
            
        except Exception as e:
            logger.error(f"Connect error: {e}", exc_info=True)
            return False
    
    @socketio.on("disconnect")
    def handle_disconnect():
        """处理断开连接事件"""
        try:
            session = online_service.disconnect(request.sid)
            if session:
                username = session["username"]
                room_id = session["room_id"]
                
                leave_room(room_id)
                room_service.leave_room(room_id, username)
                
                # 广播系统消息
                system_msg = chat_service.create_system_message(room_id, f"{username} 离开了聊天室")
                emit("system_message", system_msg, room=room_id)
                
                # 广播在线人数
                emit("online_count", {
                    "count": room_service.online_count(room_id),
                    "room_id": room_id,
                }, room=room_id)
                
                # 清理限流数据
                rate_limit_service.reset(request.sid)
                
                logger.info(f"User disconnected: {username}, sid={request.sid}")
            
        except Exception as e:
            logger.error(f"Disconnect error: {e}", exc_info=True)
    
    @socketio.on("send_message")
    def handle_message(data):
        """处理消息发送"""
        try:
            username = online_service.get_username(request.sid)
            room_id = online_service.get_room_id(request.sid)
            
            if not username or not room_id:
                emit("error", {"message": "用户未登录"})
                return
            
            # 封禁检查
            if ban_service.is_banned(username):
                emit("error", {"message": "您已被封禁"})
                return
            
            # 限流检查
            allowed, wait, reason = rate_limit_service.check_and_record(request.sid)
            if not allowed:
                emit("rate_limit", {
                    "message": reason,
                    "wait_seconds": round(wait, 1),
                })
                return
            
            # 获取消息内容
            content = data.get("content", "") if isinstance(data, dict) else str(data)
            ip = request.remote_addr
            user_agent = request.headers.get("User-Agent", "")
            
            # 处理消息
            success, message, error = chat_service.process_message(
                room_id=room_id,
                username=username,
                content=content,
                ip_address=ip,
                user_agent=user_agent,
            )
            
            if not success:
                emit("error", {"message": error or "消息发送失败"})
                return
            
            # 广播消息
            emit("new_message", message, room=room_id)
            
            logger.debug(f"Message from {username} in {room_id}: {content[:50]}")
            
        except Exception as e:
            logger.error(f"Message error: {e}", exc_info=True)
            emit("error", {"message": "消息发送失败"})
    
    @socketio.on("set_nickname")
    def handle_set_nickname(data):
        """修改昵称"""
        try:
            old_username = online_service.get_username(request.sid)
            room_id = online_service.get_room_id(request.sid)
            
            if not old_username or not room_id:
                emit("error", {"message": "用户未登录"})
                return
            
            new_name = data.get("nickname", "") if isinstance(data, dict) else str(data)
            
            # 验证昵称
            is_valid, cleaned_name, error = user_service.validate_nickname(new_name)
            if not is_valid:
                emit("error", {"message": error})
                return
            
            # 检查新昵称是否被封禁
            if ban_service.is_banned(cleaned_name):
                emit("error", {"message": "该昵称已被封禁"})
                return
            
            # 更新在线状态
            online_service.update_username(request.sid, cleaned_name)
            
            # 更新房间用户列表
            room_service.leave_room(room_id, old_username)
            room_service.join_room(room_id, cleaned_name)
            
            # 通知用户
            emit("user_info", {
                "username": cleaned_name,
                "room_id": room_id,
            })
            
            # 广播系统消息
            system_msg = chat_service.create_system_message(
                room_id,
                f"{old_username} 改名为 {cleaned_name}"
            )
            emit("system_message", system_msg, room=room_id)
            
            logger.info(f"User renamed: {old_username} -> {cleaned_name}")
            
        except Exception as e:
            logger.error(f"Set nickname error: {e}", exc_info=True)
            emit("error", {"message": "修改昵称失败"})
    
    @socketio.on("join_room")
    def handle_join_room(data):
        """加入房间"""
        try:
            username = online_service.get_username(request.sid)
            if not username:
                emit("error", {"message": "用户未登录"})
                return
            
            new_room_id = data.get("room_id", "default") if isinstance(data, dict) else "default"
            old_room_id = online_service.get_room_id(request.sid)
            
            if old_room_id == new_room_id:
                return
            
            # 离开旧房间
            if old_room_id:
                leave_room(old_room_id)
                room_service.leave_room(old_room_id, username)
                
                old_system_msg = chat_service.create_system_message(
                    old_room_id,
                    f"{username} 离开了房间"
                )
                emit("system_message", old_system_msg, room=old_room_id)
                emit("online_count", {
                    "count": room_service.online_count(old_room_id),
                    "room_id": old_room_id,
                }, room=old_room_id)
            
            # 加入新房间
            join_room(new_room_id)
            room_service.join_room(new_room_id, username)
            online_service.change_room(request.sid, new_room_id)
            
            # 发送新房间历史
            history = chat_service.get_history(new_room_id, limit=50)
            emit("history", {"messages": history, "room_id": new_room_id})
            
            # 广播新房间通知
            new_system_msg = chat_service.create_system_message(
                new_room_id,
                f"{username} 加入了房间"
            )
            emit("system_message", new_system_msg, room=new_room_id)
            emit("online_count", {
                "count": room_service.online_count(new_room_id),
                "room_id": new_room_id,
            }, room=new_room_id)
            
            logger.info(f"User {username} joined room {new_room_id}")
            
        except Exception as e:
            logger.error(f"Join room error: {e}", exc_info=True)
            emit("error", {"message": "加入房间失败"})
    
    @socketio.on("get_online_count")
    def handle_get_online_count(data):
        """获取在线人数"""
        try:
            room_id = data.get("room_id", "default") if isinstance(data, dict) else "default"
            emit("online_count", {
                "count": room_service.online_count(room_id),
                "room_id": room_id,
            })
        except Exception as e:
            logger.error(f"Get online count error: {e}")
    
    @socketio.on("ping")
    def handle_ping():
        """心跳检测"""
        online_service.heartbeat(request.sid)
        emit("pong", {"timestamp": online_service.total_connections()})
