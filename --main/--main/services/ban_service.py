"""
封禁服务
管理用户/IP封禁逻辑
"""
import threading

from database.repository import BanRepository
from extensions import redis_client


class BanService:
    """封禁服务类"""
    
    def __init__(self):
        self._lock = threading.Lock()
        # 内存缓存，提升检查性能
        self._banned_cache = set()
        self._cache_dirty = True
    
    def _load_banned_to_cache(self):
        """从数据库加载封禁列表到缓存"""
        try:
            bans = BanRepository.get_active_bans()
            with self._lock:
                self._banned_cache = {b.identifier for b in bans}
                self._cache_dirty = False
        except Exception:
            pass
    
    def is_banned(self, identifier):
        """检查是否被封禁"""
        if not identifier:
            return False
        
        # 优先查Redis
        if redis_client:
            try:
                if redis_client.exists(f"ban:{identifier}"):
                    return True
            except Exception:
                pass
        
        # 内存缓存检查
        if self._cache_dirty:
            self._load_banned_to_cache()
        
        with self._lock:
            if identifier in self._banned_cache:
                # 缓存命中后再确认数据库（防止过期）
                return BanRepository.is_banned(identifier)
        
        # 最后查数据库
        result = BanRepository.is_banned(identifier)
        return result
    
    def ban_user(self, username, reason=None, duration_seconds=None, banned_by="system"):
        """封禁用户名"""
        ban = BanRepository.ban(
            identifier=username,
            ban_type="username",
            reason=reason,
            duration_seconds=duration_seconds,
            banned_by=banned_by,
        )
        
        # 更新缓存
        with self._lock:
            self._banned_cache.add(username)
        
        # 更新Redis
        if redis_client and ban:
            try:
                if duration_seconds:
                    redis_client.setex(f"ban:{username}", duration_seconds, "1")
                else:
                    redis_client.set(f"ban:{username}", "1")
            except Exception:
                pass
        
        return ban
    
    def ban_ip(self, ip_address, reason=None, duration_seconds=None, banned_by="system"):
        """封禁IP"""
        ban = BanRepository.ban(
            identifier=ip_address,
            ban_type="ip",
            reason=reason,
            duration_seconds=duration_seconds,
            banned_by=banned_by,
        )
        
        with self._lock:
            self._banned_cache.add(ip_address)
        
        if redis_client and ban:
            try:
                if duration_seconds:
                    redis_client.setex(f"ban:{ip_address}", duration_seconds, "1")
                else:
                    redis_client.set(f"ban:{ip_address}", "1")
            except Exception:
                pass
        
        return ban
    
    def unban(self, identifier):
        """解除封禁"""
        BanRepository.unban(identifier)
        
        with self._lock:
            self._banned_cache.discard(identifier)
        
        if redis_client:
            try:
                redis_client.delete(f"ban:{identifier}")
            except Exception:
                pass
    
    def get_all_bans(self):
        """获取所有封禁"""
        return BanRepository.get_active_bans()
