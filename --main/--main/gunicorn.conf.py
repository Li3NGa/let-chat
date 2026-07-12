"""
Gunicorn生产环境配置
"""
import multiprocessing

# 监听地址
bind = "0.0.0.0:5000"

# Worker进程数（CPU核心数 * 2 + 1）
workers = multiprocessing.cpu_count() * 2 + 1

# 使用gevent异步worker
worker_class = "gevent"

# 每个worker的最大连接数
worker_connections = 1000

# 超时时间（秒）
timeout = 120
keepalive = 5

# 日志
accesslog = "logs/access.log"
errorlog = "logs/error.log"
loglevel = "info"

# 进程名称
proc_name = "chat-app"

# 优雅重启
graceful_timeout = 30

# 最大请求数后重启worker（防止内存泄漏）
max_requests = 1000
max_requests_jitter = 50
