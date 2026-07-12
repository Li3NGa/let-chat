"""
在线状态服务
管理用户在线状态、心跳检测
"""
import time
import threading
from collections import defaultdict

from extensions import redis_client


class OnlineService:
    """在线状态服务"""
    
    def __init__(self, timeout=300):
        self._timeout = timeout  # 超时秒数
        self._lock = threading.Lock()
        # sid -> {username, room_id, last_seen}
        self._sessions = {}
        # username -> set of sids
        self._user_sessions = defaultdict(set)
    
    def connect(self, sid, username, room_id="default"):
        """用户连接"""
        with self._lock:
            self._sessions[sid] = {
                "username": username,
                "room_id": room_id,
                "last_seen": time.time(),
            }
            self._user_sessions[username].add(sid)
        
        if redis_client:
            try:
                redis_client.setex(
                    f"online:{username}",
                    self._timeout,
                    room_id,
                )
            except Exception:
                pass
    
    def heartbeat(self, sid):
        """更新心跳时间"""
        with self._lock:
            if sid in self._sessions:
                self._sessions[sid]["last_seen"] = time.time()
                username = self._sessions[sid]["username"]
                room_id = self._sessions[sid]["room_id"]
                
                if redis_client:
                    try:
                        redis_client.setex(f"online:{username}", self._timeout, room_id)
                    except Exception:
                        pass
    
    def disconnect(self, sid):
        """用户断开连接"""
        with self._lock:
            session = self._sessions.pop(sid, None)
            if session:
                username = session["username"]
                self._user_sessions[username].discard(sid)
                if not self._user_sessions[username]:
                    del self._user_sessions[username]
                    # 用户完全离线
                    if redis_client:
                        try:
                            redis_client.delete(f"online:{username}")
                        except Exception:
                            pass
                return session
        return None
    
    def is_online(self, username):
        """检查用户是否在线"""
        # 优先查Redis
        if redis_client:
            try:
                return redis_client.exists(f"online:{username}") > 0
            except Exception:
                pass
        
        with self._lock:
            return username in self._user_sessions
    
    def get_user_session(self, sid):
        """获取会话信息"""
        with self._lock:
            return self._sessions.get(sid)
    
    def get_username(self, sid):
        """根据sid获取用户名"""
        with self._lock:
            session = self._sessions.get(sid)
            return session["username"] if session else None
    
    def get_room_id(self, sid):
        """根据sid获取房间ID"""
        with self._lock:
            session = self._sessions.get(sid)
            return session["room_id"] if session else None
    
    def change_room(self, sid, new_room_id):
        """切换房间"""
        with self._lock:
            if sid in self._sessions:
                old_room = self._sessions[sid]["room_id"]
                self._sessions[sid]["room_id"] = new_room_id
                return old_room, new_room_id
        return None, new_room_id
    
    def update_username(self, sid, new_username):
        """更新用户名"""
        with self._lock:
            if sid in self._sessions:
                old_username = self._sessions[sid]["username"]
                self._user_sessions[old_username].discard(sid)
                if not self._user_sessions[old_username]:
                    del self._user_sessions[old_username]
                
                self._sessions[sid]["username"] = new_username
                self._user_sessions[new_username].add(sid)
                return old_username, new_username
        return None, new_username
    
    def cleanup_timeout_sessions(self):
        """清理超时会话"""
        now = time.time()
        timeout_sids = []
        
        with self._lock:
            for sid, session in self._sessions.items():
                if now - session["last_seen"] > self._timeout:
                    timeout_sids.append(sid)
            
            for sid in timeout_sids:
                self.disconnect(sid)
        
        return len(timeout_sids)
    
    def total_online(self):
        """获取总在线用户数（去重）"""
        with self._lock:
            return len(self._user_sessions)
    
    def total_connections(self):
        """获取总连接数"""
        with self._lock:
            return len(self._sessions)
