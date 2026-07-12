# Flask Socket.IO 匿名聊天室

一个基于 Flask + Socket.IO 的运营级实时匿名聊天室项目。

## ✨ 功能特性

### 核心功能
- 🎭 **匿名游客** - 自动生成随机昵称，无需注册
- 💬 **实时聊天** - WebSocket 双向实时通信
- 🏠 **多房间支持** - 支持创建/加入不同聊天室
- 📜 **历史消息** - 进入房间自动加载历史记录
- ✏️ **自定义昵称** - 用户可随时修改昵称
- 😀 **表情支持** - 快捷表情输入

### 运营级特性
- 🛡️ **安全防护**
  - XSS 防护（HTML 自动转义）
  - 敏感词内容过滤
  - IP/用户名封禁系统
  - 消息发送频率限流（令牌桶算法）

- 📊 **可观测性**
  - 结构化日志系统（控制台 + 文件轮转）
  - 健康检查端点 `/health`
  - 在线人数实时统计
  - 请求耗时监控

- 🏗️ **架构设计**
  - Flask 应用工厂模式
  - 分层架构（路由/服务/数据访问）
  - Repository 模式封装数据库
  - 线程安全的内存状态管理
  - Redis 支持（分布式部署）

- 🚀 **部署就绪**
  - Docker 一键部署
  - Gunicorn 生产配置
  - Nginx 反向代理配置
  - 环境变量配置管理
  - 健康检查支持

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| Web 框架 | Flask 3.0 |
| 实时通信 | Flask-SocketIO 5.3 |
| 数据库 | SQLAlchemy + SQLite/PostgreSQL |
| 缓存/队列 | Redis |
| 限流 | Flask-Limiter |
| 异步服务器 | Gevent |
| 部署 | Docker + Gunicorn |

## 🚀 快速开始

### 本地开发

1. 安装依赖
```bash
pip install -r requirements.txt
```

2. 配置环境变量（可选）
```bash
cp .env.example .env
# 编辑 .env 文件
```

3. 启动服务
```bash
python run.py
```

4. 访问 http://localhost:5000

### Docker 部署

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f web

# 停止
docker-compose down
```

## 📁 项目结构

```
.
├── app/                    # 应用工厂
│   └── __init__.py
├── config.py               # 配置管理
├── extensions.py           # Flask 扩展初始化
├── events.py               # Socket.IO 事件处理
├── routes.py               # HTTP 路由
├── run.py                  # 启动入口
│
├── models/                 # 数据模型
│   ├── message.py
│   └── user.py
│
├── services/               # 业务服务层
│   ├── chat_service.py     # 聊天服务
│   ├── user_service.py     # 用户服务
│   ├── room_service.py     # 房间服务
│   ├── online_service.py   # 在线状态
│   ├── ban_service.py      # 封禁服务
│   ├── rate_limit_service.py  # 限流服务
│   └── persistence_service.py
│
├── database/               # 数据访问层
│   └── repository.py
│
├── security/               # 安全模块
│   └── message_filter.py
│
├── middlewares/            # 中间件
│   └── auth.py
│
├── utils/                  # 工具函数
│   ├── nickname.py
│   └── response.py
│
├── templates/              # 模板
│   └── index.html
├── static/                 # 静态资源
│   ├── css/style.css
│   └── js/chat.js
│
├── tests/                  # 测试
├── deploy/                 # 部署配置
├── nginx/                  # Nginx 配置
├── docs/                   # 文档
└── docker-compose.yml
```

## 🔌 API 接口

### 公共接口

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/history` | GET | 获取历史消息 |
| `/api/online` | GET | 获取在线人数 |
| `/api/rooms` | GET | 获取活跃房间 |

### 管理员接口

| 端点 | 方法 | 说明 |
|------|------|------|
| `/admin/status` | GET | 系统状态 |
| `/admin/ban` | POST | 添加封禁 |
| `/admin/unban/:id` | POST | 解除封禁 |
| `/admin/bans` | GET | 封禁列表 |

## ⚙️ 配置说明

所有配置通过环境变量设置，主要配置项：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `SECRET_KEY` | dev-secret | 会话密钥（生产必改） |
| `DATABASE_URL` | sqlite:///chat.db | 数据库连接 |
| `REDIS_URL` | redis://localhost:6379/0 | Redis 地址 |
| `MESSAGES_PER_MINUTE` | 30 | 每分钟消息限制 |
| `MAX_MESSAGE_LENGTH` | 500 | 单条消息最大长度 |
| `LOG_LEVEL` | INFO | 日志级别 |

## 🔒 安全说明

1. **生产环境务必修改 `SECRET_KEY`**
2. 管理员接口建议增加鉴权中间件
3. 建议配置 Nginx 反向代理并启用 HTTPS
4. 敏感词列表可根据业务需求扩展
5. 封禁系统支持用户名和 IP 两种维度

## 📈 性能优化

- 数据库连接池 + 连接复用
- 消息限流防止刷屏攻击
- 内存缓存 + Redis 二级缓存
- 静态资源可配置 CDN
- Gevent 异步处理高并发连接

## 📝 License

MIT
