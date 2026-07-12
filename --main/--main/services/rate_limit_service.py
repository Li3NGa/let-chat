"""
限流服务
基于令牌桶算法的消息发送频率限制
"""
import time
import threading
from collections import defaultdict

from extensions import redis_client


class RateLimitService:
    """限流服务类"""
    
    def __init__(self, messages_per_minute=30, min_interval=1.0):
        self._messages_per_minute = messages_per_minute
        self._min_interval = min_interval  # 两条消息最小间隔（秒）
        self._lock = threading.Lock()
        
        # 内存限流数据
        # identifier -> {last_time, count, window_start}
        self._rate_data = defaultdict(lambda: {
            "last_time": 0,
            "count": 0,
            "window_start": 0,
        })
    
    def check_and_record(self, identifier):
        """
        检查限流并记录请求
        
        Returns:
            tuple: (allowed, wait_seconds, reason)
        """
        if not identifier:
            return True, 0, ""
        
        # 优先使用Redis限流（分布式环境）
        if redis_client:
            return self._redis_check(identifier)
        
        # 内存限流
        return self._memory_check(identifier)
    
    def _memory_check(self, identifier):
        """内存限流"""
        now = time.time()
        
        with self._lock:
            data = self._rate_data[identifier]
            
            # 最小间隔检查
            if now - data["last_time"] < self._min_interval:
                wait = self._min_interval - (now - data["last_time"])
                return False, wait, "发送过于频繁"
            
            # 滑动窗口检查（每分钟）
            window_start = now - 60
            if data["window_start"] < window_start:
                # 重置窗口
                data["window_start"] = now
                data["count"] = 0
            
            if data["count"] >= self._messages_per_minute:
                # 计算需要等待的时间
                wait = 60 - (now - data["window_start"])
                return False, max(wait, 0), "超过每分钟消息限制"
            
            # 通过限流，记录
            data["last_time"] = now
            data["count"] += 1
            
            return True, 0, ""
    
    def _redis_check(self, identifier):
        """Redis限流（滑动窗口）"""
        key = f"ratelimit:{identifier}"
        now = time.time()
        
        try:
            pipe = redis_client.pipeline()
            
            # 移除窗口外的记录
            pipe.zremrangebyscore(key, 0, now - 60)
            # 获取当前窗口内数量
            pipe.zcard(key)
            # 添加当前请求
            pipe.zadd(key, {str(now): now})
            # 设置过期时间
            pipe.expire(key, 65)
            
            results = pipe.execute()
            current_count = results[1]
            
            if current_count >= self._messages_per_minute:
                return False, 60, "超过每分钟消息限制"
            
            return True, 0, ""
            
        except Exception:
            # Redis失败降级到内存
            return self._memory_check(identifier)
    
    def reset(self, identifier):
        """重置某个用户的限流计数"""
        with self._lock:
            if identifier in self._rate_data:
                del self._rate_data[identifier]
        
        if redis_client:
            try:
                redis_client.delete(f"ratelimit:{identifier}")
            except Exception:
                pass
    
    def cleanup_expired(self):
        """清理过期的限流数据"""
        now = time.time()
        expired = []
        
        with self._lock:
            for identifier, data in self._rate_data.items():
                if now - data["last_time"] > 120:  # 2分钟无活动则清理
                    expired.append(identifier)
            
            for identifier in expired:
                del self._rate_data[identifier]
        
        return len(expired)
