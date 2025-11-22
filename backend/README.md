# AI儿童绘画动画后端服务

基于FastAPI + LangChain + LangGraph的AI绘画分析后端服务

## 技术栈

- **框架**: FastAPI 0.104.1 + Python 3.13
- **AI能力**: LangChain + LangGraph + 大模型API (支持OpenAI、Claude等)
- **数据库**: PostgreSQL + SQLAlchemy 2.0
- **缓存**: Redis
- **部署**: Docker + Uvicorn
- **配置管理**: Pydantic Settings + 多环境支持

## 功能特性

- 🎨 AI绘画内容识别（角色、场景、物体）
- 📖 智能故事生成和分镜脚本
- 🎭 多模态AI处理（图像+文本）
- 📱 异步任务处理和进度跟踪
- 🔐 JWT用户认证和授权
- 📁 文件上传和管理（支持缩略图生成）
- 🚀 高性能异步API
- 🔧 多环境配置支持（开发/测试/生产）

## 快速开始

### 环境要求
- Python 3.13+
- PostgreSQL 15+
- Redis 7+

### 安装依赖
```bash
pip install -r requirements.txt
```

### 环境配置
```bash
# 复制环境配置文件
cp config/development.env.example config/development.env
# 编辑.env文件配置数据库和API密钥
```

### 数据库初始化
```bash
# 服务启动时会自动创建数据库表结构
python start_backend.py
```

### 启动服务
```bash
# 开发环境（使用启动脚本）
python start_backend.py

# 或者直接运行
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

# 生产环境
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001
```

## API文档

启动服务后访问：
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## 项目结构

```
backend/
├── app/                          # 主应用目录
│   ├── api/                      # API路由模块
│   │   ├── __init__.py          # 路由聚合与注册
│   │   ├── auth.py              # 用户认证相关接口
│   │   └── drawings.py          # 绘画作品相关接口
│   ├── core/                     # 核心配置与基础设施
│   │   ├── __init__.py
│   │   ├── config.py            # 多环境配置管理（支持开发/测试/生产）
│   │   └── database.py          # 数据库与Redis连接管理
│   ├── models/                   # SQLAlchemy数据模型
│   │   ├── __init__.py
│   │   ├── user.py              # 用户模型
│   │   ├── child.py             # 儿童信息模型
│   │   ├── drawing.py           # 绘画作品模型
│   │   ├── ai_analysis.py       # AI分析结果模型
│   │   ├── story_script.py      # 故事情节脚本模型
│   │   ├── animation.py         # 动画输出模型
│   │   ├── voice_over.py        # 配音元数据模型
│   │   ├── sms_code.py          # 短信验证码模型
│   │   └── user_token.py        # 用户刷新令牌模型
│   ├── schemas/                  # Pydantic请求/响应模型
│   │   ├── __init__.py
│   │   ├── auth.py              # 认证相关Schema
│   │   ├── drawing.py           # 绘画作品Schema
│   │   └── user.py              # 用户Schema
│   ├── services/                 # 业务逻辑与AI服务
│   │   ├── __init__.py
│   │   ├── auth.py              # 认证服务（注册/登录/短信验证）
│   │   ├── drawing.py           # 绘画作品服务（上传/分析/故事生成）
│   │   ├── ai_service.py        # AI分析服务（绘画分析+故事生成）
│   │   ├── llm_service.py       # 大模型统一封装服务
│   │   ├── animation_service.py # 动画内容生成服务
│   │   ├── file_service.py      # 文件上传与缩略图生成服务
│   │   └── storage.py           # 通用存储服务
│   ├── utils/                    # 工具函数
│   │   ├── __init__.py
│   │   ├── logger.py            # 结构化日志配置
│   │   └── security.py          # 安全相关工具
│   └── main.py                   # FastAPI应用入口与生命周期管理
├── config/                       # 环境配置文件
│   ├── development.env          # 开发环境配置
│   ├── testing.env              # 测试环境配置
│   ├── production.env           # 生产环境配置
│   └── development.env.example  # 开发环境配置示例
├── scripts/                      # 辅助脚本
│   └── check_users.py           # 用户表检查与初始化脚本
├── uploads/                      # 文件上传目录
│   ├── images/                  # 原始图片
│   ├── thumbnails/              # 缩略图
│   └── videos/                  # 生成的视频
├── logs/                         # 应用日志目录
│   └── app.log                  # 主日志文件
├── requirements.txt             # Python依赖包
├── start_backend.py             # 后端服务启动脚本
├── ENVIRONMENT_GUIDE.md        # 环境配置指南
├── ENVIRONMENT_USAGE.md         # 环境使用说明
└── README.md                    # 本文档
```

## 核心功能模块详解

### 🔧 配置管理模块
- **文件位置**: `app/core/config.py`
- **功能**: 多环境配置管理，支持开发/测试/生产环境
- **关键配置**: 
  - 数据库连接: `DATABASE_URL`, `DB_SCHEMA`
  - Redis缓存: `REDIS_URL`
  - 大模型配置: `LLM_PROVIDER`, `LLM_MODEL_NAME`, `LLM_API_KEY`, `LLM_BASE_URL`
  - JWT认证: `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`
  - 文件上传: `MAX_FILE_SIZE`, `UPLOAD_DIR`, `ALLOWED_IMAGE_TYPES`

### 🗄️ 数据库模块
- **文件位置**: `app/core/database.py`
- **功能**: PostgreSQL + Redis连接管理，支持异步操作
- **关键组件**:
  - 异步数据库引擎: 支持PostgreSQL，自动设置schema
  - Redis连接池: 高性能缓存支持
  - 会话管理: `AsyncSessionLocal`和`get_db`依赖注入
  - 健康检查: 数据库和Redis连接状态监控

### 🤖 AI服务模块
- **文件位置**: `app/services/ai_service.py`
- **功能**: 绘画内容分析和故事生成
- **核心服务**:
  - `AIAnalysisService`: 绘画分析服务，识别角色、场景、故事潜力
  - `StoryGenerationService`: 基于LangGraph的故事生成工作流
  - 支持多模态输入（图像+文本），返回结构化JSON结果
  - 包含错误处理和默认分析兜底机制

### 🧠 大模型服务模块
- **文件位置**: `app/services/llm_service.py`
- **功能**: 大模型统一封装，支持多种提供商
- **核心功能**:
  - 统一初始化: 支持OpenAI、Claude、Gemini等
  - 异步调用: `generate_response`和`generate_stream_response`
  - 批量处理: `batch_generate`接口
  - 配置管理: 温度、最大token数等参数配置

### 📱 API路由模块
- **文件位置**: `app/api/`
- **功能**: RESTful API接口定义
- **主要接口**:
  - 认证接口: 注册、登录、短信验证、令牌刷新（`auth.py`）
  - 绘画接口: 上传、分析、故事生成、作品管理（`drawings.py`）
  - 统一前缀: `/api/v1`，支持Swagger文档自动生成

### 🎨 绘画作品服务模块
- **文件位置**: `app/services/drawing.py`
- **功能**: 绘画作品全生命周期管理
- **核心功能**:
  - 文件上传: 支持图片上传和缩略图生成
  - AI分析: 调用大模型分析绘画内容
  - 故事生成: 基于分析结果生成儿童故事
  - 作品管理: CRUD操作和状态管理

## 环境变量配置

### 开发环境配置示例（config/development.env）
```env
# 应用配置
APP_NAME="AI儿童绘画动画"
APP_VERSION="1.0.0"
APP_ENV=development
DEBUG=true

# 数据库配置
DATABASE_URL=postgresql://postgres:password@localhost:5432/draw
DB_SCHEMA=draw

# Redis配置
REDIS_URL=redis://localhost:6379/0

# 大模型配置（支持多模型切换）
LLM_PROVIDER=openai
LLM_MODEL_NAME=gpt-4.1
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://yaiapix.ymxmht.cn/v1
LLM_TEMPERATURE=0.0
LLM_MAX_TOKENS=2000

# JWT配置
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 文件上传配置
MAX_FILE_SIZE=10485760  # 10MB
UPLOAD_DIR=uploads/
ALLOWED_IMAGE_TYPES=image/jpeg,image/jpg,image/png,image/webp

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### 多环境支持
- **开发环境**: `config/development.env`
- **测试环境**: `config/testing.env`
- **生产环境**: `config/production.env`

环境切换命令：
```bash
# 切换到测试环境
python scripts/switch_env.py testing

# 切换到生产环境
python scripts/switch_env.py production
```

## 部署说明

### Docker部署
```bash
# 构建镜像
docker build -t ai-children-drawing-backend .

# 运行容器
docker run -d -p 8001:8001 --env-file config/production.env ai-children-drawing-backend
```

### 生产环境部署要点
- 使用Gunicorn + Uvicorn工作进程
- Nginx反向代理配置
- PostgreSQL主从复制
- Redis集群配置
- 环境变量安全管理

## 监控和日志

### 日志系统
- **结构化日志**: 使用structlog输出JSON格式日志
- **日志文件**: `logs/app.log`，支持自动轮转
- **日志级别**: DEBUG、INFO、WARNING、ERROR、CRITICAL

### 健康检查
- **接口地址**: `http://localhost:8001/health`
- **检查内容**: 数据库连接、Redis连接、API响应状态

## 开发规范

### 代码规范
- 遵循PEP 8编码规范
- 使用Black代码格式化工具
- 完整的类型注解
- 异步编程模式

### API设计规范
- RESTful设计原则
- 统一的响应格式
- 完整的错误处理
- 自动生成API文档

### 数据库规范
- 使用SQLAlchemy ORM
- 支持数据库迁移（Alembic）
- 完整的索引设计
- 外键约束和事务管理

## 测试

### 单元测试
```bash
# 运行所有测试
pytest tests/

# 运行特定模块测试
pytest tests/test_auth.py
```

### 集成测试
```bash
# API接口测试
pytest tests/integration/

# AI服务测试
pytest tests/test_ai_services.py
```

## 相关文档

- [环境配置指南](ENVIRONMENT_GUIDE.md) - 详细的环境配置说明
- [环境使用说明](ENVIRONMENT_USAGE.md) - 多环境切换和使用指南
- [API文档](http://localhost:8001/docs) - Swagger UI接口文档

## 支持与联系

如有问题或建议，请通过以下方式联系：
- 提交Issue到项目仓库
- 查看API文档和错误日志
- 参考环境配置和部署指南