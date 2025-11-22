## 1. 架构设计

```mermaid
graph TD
    A[用户浏览器/移动端] --> B[React前端应用]
    B --> C[FastAPI后端服务]
    C --> D[PostgreSQL数据库]
    C --> E[Redis缓存]
    C --> F[MinIO/S3对象存储]
    C --> G[LangChain AI服务]
    C --> H[外部AI API]
    
    subgraph "前端层"
        B
    end
    
    subgraph "后端服务层"
        C
        G
    end
    
    subgraph "数据存储层"
        D
        E
        F
    end
    
    subgraph "AI能力层"
        G
        H
    end
    
    subgraph "外部服务"
        H
        I[短信服务]
        J[CDN服务]
    end
    
    C --> I
    F --> J
```

## 2. 技术描述

- **后端框架**: FastAPI@0.104 + Python@3.11 + Uvicorn
- **数据库**: PostgreSQL@15 + SQLAlchemy@2.0 + Alembic
- **缓存**: Redis@7 + redis-py@5.0
- **文件存储**: MinIO@latest 或 AWS S3
- **AI框架**: LangChain@0.1 + LangGraph + OpenAI API
- **认证**: PyJWT@2.8 + python-jose@3.3
- **短信服务**: 阿里云短信/腾讯云短信
- **任务队列**: Celery@5.3 + Redis/RabbitMQ
- **容器化**: Docker + Docker Compose
- **监控**: Prometheus + Grafana + Sentry

## 3. 项目结构

```
backend/
├── app/
│   ├── api/                    # API路由层
│   │   ├── v1/                # API版本1
│   │   │   ├── auth.py        # 认证相关接口
│   │   │   ├── users.py       # 用户管理接口
│   │   │   ├── drawings.py    # 绘画作品接口
│   │   │   ├── animations.py  # 动画生成接口
│   │   │   ├── ai_analysis.py # AI分析接口
│   │   │   └── upload.py      # 文件上传接口
│   │   └── deps.py            # 依赖注入
│   ├── core/                  # 核心配置
│   │   ├── config.py          # 配置管理
│   │   ├── security.py        # 安全相关
│   │   └── exceptions.py      # 自定义异常
│   ├── crud/                  # 数据库操作层
│   │   ├── base.py            # 基础CRUD
│   │   ├── user.py            # 用户CRUD
│   │   ├── drawing.py         # 绘画CRUD
│   │   └── animation.py       # 动画CRUD
│   ├── db/                    # 数据库相关
│   │   ├── base.py            # 数据库基类
│   │   ├── session.py         # 会话管理
│   │   └── init_db.py         # 数据库初始化
│   ├── models/                # 数据模型
│   │   ├── user.py            # 用户模型
│   │   ├── drawing.py         # 绘画模型
│   │   ├── animation.py       # 动画模型
│   │   └── ai_analysis.py     # AI分析模型
│   ├── schemas/               # Pydantic模型
│   │   ├── user.py            # 用户模式
│   │   ├── drawing.py         # 绘画模式
│   │   └── animation.py       # 动画模式
│   ├── services/              # 业务逻辑层
│   │   ├── auth.py            # 认证服务
│   │   ├── sms.py             # 短信服务
│   │   ├── storage.py         # 文件存储服务
│   │   ├── ai_service.py      # AI分析服务
│   │   └── animation.py       # 动画生成服务
│   ├── utils/                 # 工具函数
│   │   ├── jwt.py             # JWT工具
│   │   ├── validators.py      # 验证器
│   │   └── image_processor.py # 图片处理
│   ├── workers/               # 异步任务
│   │   ├── tasks.py           # Celery任务
│   │   └── ai_tasks.py        # AI处理任务
│   ├── ai/                    # AI相关模块
│   │   ├── chains/            # LangChain链
│   │   ├── agents/            # AI代理
│   │   ├── prompts/           # 提示词模板
│   │   └── workflows/         # LangGraph工作流
│   └── main.py                # 应用入口
├── alembic/                   # 数据库迁移
├── tests/                     # 测试代码
├── docker/                    # Docker配置
├── scripts/                   # 脚本文件
├── requirements/              # 依赖文件
├── .env.example              # 环境变量示例
├── docker-compose.yml        # Docker编排
└── Dockerfile               # Docker镜像
```

## 4. 核心API设计

### 4.1 认证相关API

#### 发送短信验证码
```http
POST /api/v1/auth/send-sms-code
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| phone | string | 是 | 手机号 |
| type | string | 是 | 验证码类型: register/login/reset |

响应示例：
```json
{
  "success": true,
  "message": "验证码已发送",
  "data": {
    "expire_time": 300
  }
}
```

#### 手机号登录
```http
POST /api/v1/auth/login-phone
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| phone | string | 是 | 手机号 |
| code | string | 是 | 短信验证码 |

响应示例：
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGc...",
    "refresh_token": "eyJhbGc...",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": "uuid",
      "phone": "138****8888",
      "nickname": "用户昵称",
      "avatar_url": "https://...",
      "membership_type": "free"
    }
  }
}
```

#### Token刷新
```http
POST /api/v1/auth/refresh
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| refresh_token | string | 是 | 刷新令牌 |

### 4.2 文件上传API

#### 图片上传（预签名URL）
```http
POST /api/v1/upload/presigned-url
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| filename | string | 是 | 文件名 |
| content_type | string | 是 | 文件类型 |
| file_size | integer | 是 | 文件大小(字节) |

响应示例：
```json
{
  "success": true,
  "data": {
    "upload_url": "https://minio.example.com/...",
    "file_key": "drawings/2024/01/uuid.jpg",
    "expires_in": 3600
  }
}
```

#### 上传完成通知
```http
POST /api/v1/upload/complete
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| file_key | string | 是 | 文件key |
| file_size | integer | 是 | 文件大小 |
| checksum | string | 是 | 文件校验和 |

### 4.3 绘画作品API

#### 创建绘画作品
```http
POST /api/v1/drawings
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| title | string | 是 | 作品标题 |
| image_url | string | 是 | 图片URL |
| child_age | integer | 是 | 孩子年龄 |
| description | string | 否 | 作品描述 |
| child_name | string | 否 | 孩子姓名 |

响应示例：
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "title": "我的小猫",
    "image_url": "https://...",
    "status": "pending",
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

#### 获取绘画列表
```http
GET /api/v1/drawings
```

查询参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| page | integer | 否 | 页码，默认1 |
| page_size | integer | 否 | 每页数量，默认20 |
| status | string | 否 | 状态筛选 |
| child_id | string | 否 | 孩子ID筛选 |

#### 获取绘画详情
```http
GET /api/v1/drawings/{drawing_id}
```

### 4.4 AI分析API

#### 启动AI分析
```http
POST /api/v1/ai/analyze/{drawing_id}
```

响应示例：
```json
{
  "success": true,
  "data": {
    "analysis_id": "uuid",
    "status": "processing",
    "estimated_time": 30
  }
}
```

#### 获取分析结果
```http
GET /api/v1/ai/analyze/{drawing_id}/result
```

响应示例：
```json
{
  "success": true,
  "data": {
    "analysis_id": "uuid",
    "status": "completed",
    "characters": [
      {
        "name": "小猫",
        "type": "animal",
        "position": {"x": 0.3, "y": 0.4},
        "confidence": 0.95
      }
    ],
    "scenes": [
      {
        "type": "outdoor",
        "elements": ["草地", "太阳", "云朵"],
        "confidence": 0.88
      }
    ],
    "story_script": {
      "title": "小猫的冒险",
      "scenes": [
        {
          "scene_id": 1,
          "description": "小猫在草地上玩耍",
          "duration": 5,
          "animation_type": "fade_in"
        }
      ]
    }
  }
}
```

### 4.5 动画生成API

#### 创建动画
```http
POST /api/v1/animations
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| drawing_id | string | 是 | 绘画ID |
| style | string | 是 | 动画风格 |
| duration | integer | 是 | 动画时长(秒) |
| voice_type | string | 否 | 配音类型 |
| voice_text | string | 否 | 配音文本 |

响应示例：
```json
{
  "success": true,
  "data": {
    "animation_id": "uuid",
    "status": "processing",
    "progress": 0,
    "estimated_time": 120
  }
}
```

#### 获取动画状态
```http
GET /api/v1/animations/{animation_id}/status
```

#### 获取动画详情
```http
GET /api/v1/animations/{animation_id}
```

响应示例：
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "drawing_id": "uuid",
    "video_url": "https://...",
    "thumbnail_url": "https://...",
    "duration": 30,
    "file_size": 5242880,
    "status": "completed",
    "settings": {
      "style": "cartoon",
      "voice_type": "child",
      "resolution": "1080p"
    },
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

## 5. 数据模型设计

### 5.1 实体关系图

```mermaid
erDiagram
    USER ||--o{ DRAWING : uploads
    USER ||--o{ CHILD_PROFILE : manages
    USER ||--o{ ANIMATION : creates
    USER ||--o{ SMS_CODE : receives
    DRAWING ||--|| AI_ANALYSIS : has_one
    DRAWING ||--o{ ANIMATION : generates
    ANIMATION ||--o{ VOICE_OVER : contains
    
    USER {
        uuid id PK
        string phone UK
        string email UK
        string nickname
        string avatar_url
        string membership_type
        boolean is_active
        timestamp last_login_at
        timestamp created_at
        timestamp updated_at
    }
    
    CHILD_PROFILE {
        uuid id PK
        uuid user_id FK
        string name
        integer age
        string gender
        json preferences
        timestamp created_at
        timestamp updated_at
    }
    
    DRAWING {
        uuid id PK
        uuid user_id FK
        uuid child_id FK
        string title
        string image_url
        string image_key
        integer image_width
        integer image_height
        json metadata
        string status
        json tags
        timestamp created_at
        timestamp updated_at
    }
    
    AI_ANALYSIS {
        uuid id PK
        uuid drawing_id FK
        json characters
        json scenes
        json elements
        json story_script
        float confidence_score
        integer processing_time
        string error_message
        json model_info
        timestamp analyzed_at
        timestamp created_at
    }
    
    ANIMATION {
        uuid id PK
        uuid drawing_id FK
        uuid user_id FK
        string video_url
        string video_key
        string thumbnail_url
        string thumbnail_key
        json settings
        integer duration
        integer file_size
        string status
        json processing_info
        timestamp created_at
        timestamp updated_at
    }
    
    VOICE_OVER {
        uuid id PK
        uuid animation_id FK
        string voice_type
        string text_content
        string audio_url
        string audio_key
        boolean is_ai_generated
        json voice_settings
        timestamp created_at
    }
    
    SMS_CODE {
        uuid id PK
        uuid user_id FK
        string phone
        string code
        string type
        integer expire_time
        boolean is_used
        timestamp created_at
    }
```

### 5.2 数据库表结构

#### 用户表 (users)
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phone VARCHAR(20) UNIQUE,
    email VARCHAR(255) UNIQUE,
    nickname VARCHAR(100) NOT NULL,
    avatar_url TEXT,
    membership_type VARCHAR(20) DEFAULT 'free' CHECK (membership_type IN ('free', 'premium', 'enterprise')),
    is_active BOOLEAN DEFAULT true,
    last_login_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_membership ON users(membership_type);
```

#### 孩子档案表 (child_profiles)
```sql
CREATE TABLE child_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    age INTEGER CHECK (age >= 0 AND age <= 18),
    gender VARCHAR(10) CHECK (gender IN ('male', 'female', 'other')),
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_child_profiles_user_id ON child_profiles(user_id);
```

#### 绘画作品表 (drawings)
```sql
CREATE TABLE drawings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    child_id UUID REFERENCES child_profiles(id) ON DELETE SET NULL,
    title VARCHAR(200) NOT NULL,
    image_url TEXT NOT NULL,
    image_key TEXT NOT NULL,
    image_width INTEGER,
    image_height INTEGER,
    description TEXT,
    metadata JSONB DEFAULT '{}',
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    tags JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_drawings_user_id ON drawings(user_id);
CREATE INDEX idx_drawings_child_id ON drawings(child_id);
CREATE INDEX idx_drawings_status ON drawings(status);
CREATE INDEX idx_drawings_created_at ON drawings(created_at DESC);
```

#### AI分析结果表 (ai_analyses)
```sql
CREATE TABLE ai_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    drawing_id UUID UNIQUE NOT NULL REFERENCES drawings(id) ON DELETE CASCADE,
    characters JSONB DEFAULT '[]',
    scenes JSONB DEFAULT '[]',
    elements JSONB DEFAULT '[]',
    story_script JSONB DEFAULT '{}',
    confidence_score FLOAT CHECK (confidence_score >= 0 AND confidence_score <= 1),
    processing_time INTEGER,
    error_message TEXT,
    model_info JSONB DEFAULT '{}',
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ai_analyses_drawing_id ON ai_analyses(drawing_id);
CREATE INDEX idx_ai_analyses_confidence ON ai_analyses(confidence_score DESC);
```

#### 动画作品表 (animations)
```sql
CREATE TABLE animations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    drawing_id UUID NOT NULL REFERENCES drawings(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    video_url TEXT,
    video_key TEXT,
    thumbnail_url TEXT,
    thumbnail_key TEXT,
    settings JSONB DEFAULT '{}',
    duration INTEGER DEFAULT 0,
    file_size BIGINT,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    processing_info JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_animations_user_id ON animations(user_id);
CREATE INDEX idx_animations_drawing_id ON animations(drawing_id);
CREATE INDEX idx_animations_status ON animations(status);
CREATE INDEX idx_animations_created_at ON animations(created_at DESC);
```

## 6. LangChain工作流设计

### 6.1 AI分析工作流

```mermaid
graph TD
    A[上传图片] --> B[图像预处理]
    B --> C[角色识别]
    B --> D[场景分析]
    B --> E[元素提取]
    C --> F[角色分类]
    D --> G[场景分类]
    E --> H[物体识别]
    F --> I[故事生成]
    G --> I
    H --> I
    I --> J[分镜脚本生成]
    J --> K[置信度评估]
    K --> L[结果输出]
```

### 6.2 LangChain配置

#### 角色识别链
```python
# app/ai/chains/character_recognition.py
from langchain.prompts import ChatPromptTemplate
from langchain.schema import StrOutputParser
from langchain_openai import ChatOpenAI

class CharacterRecognitionChain:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-vision-preview",
            temperature=0.3,
            max_tokens=1000
        )
        
        self.prompt = ChatPromptTemplate.from_template("""
        分析这张儿童绘画，识别其中的角色：
        
        图片URL: {image_url}
        
        请识别以下信息：
        1. 角色类型（人物、动物、植物、物品等）
        2. 角色特征（颜色、形状、表情等）
        3. 角色在画面中的位置
        4. 角色的动作或状态
        
        请以JSON格式返回结果，包含confidence分数。
        """)
        
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    async def analyze(self, image_url: str) -> dict:
        result = await self.chain.ainvoke({"image_url": image_url})
        return self.parse_result(result)
```

#### 故事生成工作流
```python
# app/ai/workflows/story_generation.py
from langgraph.graph import StateGraph
from typing import TypedDict, List
from langchain_openai import ChatOpenAI

class StoryState(TypedDict):
    characters: List[dict]
    scenes: List[dict]
    elements: List[dict]
    story_title: str
    story_script: dict
    target_age: int

class StoryGenerationWorkflow:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.7)
        self.workflow = self._build_workflow()
    
    def _build_workflow(self):
        workflow = StateGraph(StoryState)
        
        # 添加节点
        workflow.add_node("generate_title", self._generate_title)
        workflow.add_node("create_storyline", self._create_storyline)
        workflow.add_node("generate_script", self._generate_script)
        workflow.add_node("adapt_for_age", self._adapt_for_age)
        
        # 设置入口和出口
        workflow.set_entry_point("generate_title")
        workflow.add_edge("generate_title", "create_storyline")
        workflow.add_edge("create_storyline", "generate_script")
        workflow.add_edge("generate_script", "adapt_for_age")
        workflow.set_finish_point("adapt_for_age")
        
        return workflow.compile()
    
    async def generate(self, state: StoryState) -> StoryState:
        return await self.workflow.ainvoke(state)
    
    def _generate_title(self, state: StoryState) -> StoryState:
        # 生成故事标题逻辑
        pass
    
    def _create_storyline(self, state: StoryState) -> StoryState:
        # 创建故事情节逻辑
        pass
    
    def _generate_script(self, state: StoryState) -> StoryState:
        # 生成分镜脚本逻辑
        pass
    
    def _adapt_for_age(self, state: StoryState) -> StoryState:
        # 根据年龄调整内容逻辑
        pass
```

### 6.3 AI服务集成

#### 多模型支持
```python
# app/services/ai_service.py
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod

class AIAnalysisService:
    def __init__(self):
        self.models = {
            "character": CharacterRecognitionModel(),
            "scene": SceneAnalysisModel(),
            "story": StoryGenerationModel(),
            "voice": VoiceGenerationModel()
        }
    
    async def analyze_drawing(self, drawing_id: str, image_url: str) -> Dict[str, Any]:
        """分析绘画作品"""
        try:
            # 并行执行多个分析任务
            tasks = [
                self.models["character"].analyze(image_url),
                self.models["scene"].analyze(image_url),
                self.models["story"].generate(image_url)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 整合结果
            analysis_result = {
                "drawing_id": drawing_id,
                "characters": results[0] if not isinstance(results[0], Exception) else [],
                "scenes": results[1] if not isinstance(results[1], Exception) else [],
                "story_script": results[2] if not isinstance(results[2], Exception) else {},
                "confidence_score": self._calculate_confidence(results),
                "analyzed_at": datetime.utcnow()
            }
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"AI分析失败: {str(e)}")
            raise
```

## 7. 异步任务处理

### 7.1 Celery配置

```python
# app/workers/config.py
from celery import Celery
import os

celery_app = Celery(
    "drawing_animation",
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0")
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30分钟
    task_soft_time_limit=25 * 60,  # 25分钟
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)
```

### 7.2 AI分析任务

```python
# app/workers/ai_tasks.py
from celery import Task
from app.workers.config import celery_app
from app.services.ai_service import AIAnalysisService

class AIAnalysisTask(Task):
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        # 任务失败处理
        drawing_id = args[0]
        # 更新数据库状态为失败
        # 发送失败通知等
        pass

@celery_app.task(base=AIAnalysisTask, bind=True)
def process_ai_analysis(self, drawing_id: str, image_url: str):
    """处理AI分析任务"""
    try:
        # 更新状态为处理中
        update_drawing_status(drawing_id, "processing")
        
        # 执行AI分析
        ai_service = AIAnalysisService()
        result = await ai_service.analyze_drawing(drawing_id, image_url)
        
        # 保存分析结果
        save_analysis_result(drawing_id, result)
        
        # 更新状态为完成
        update_drawing_status(drawing_id, "completed")
        
        return {
            "drawing_id": drawing_id,
            "status": "completed",
            "result": result
        }
        
    except Exception as exc:
        # 更新状态为失败
        update_drawing_status(drawing_id, "failed")
        
        # 重试机制
        raise self.retry(
            exc=exc,
            countdown=60,
            max_retries=3
        )
```

### 7.3 动画生成任务

```python
# app/workers/animation_tasks.py
@celery_app.task(bind=True)
def generate_animation(self, animation_id: str, drawing_id: str, settings: dict):
    """生成动画任务"""
    try:
        # 获取绘画信息和AI分析结果
        drawing = get_drawing_by_id(drawing_id)
        analysis = get_ai_analysis_by_drawing_id(drawing_id)
        
        # 更新动画状态
        update_animation_status(animation_id, "processing")
        
        # 生成动画帧
        frames = generate_animation_frames(
            drawing.image_url,
            analysis.story_script,
            settings
        )
        
        # 合成视频
        video_data = compose_video(
            frames,
            settings.get("duration", 30),
            settings.get("fps", 24)
        )
        
        # 上传到对象存储
        video_url = upload_to_storage(video_data, f"animations/{animation_id}/video.mp4")
        thumbnail_url = generate_thumbnail(video_data, animation_id)
        
        # 更新动画信息
        update_animation_complete(
            animation_id,
            video_url=video_url,
            thumbnail_url=thumbnail_url,
            duration=settings.get("duration", 30),
            file_size=len(video_data)
        )
        
        return {
            "animation_id": animation_id,
            "status": "completed",
            "video_url": video_url
        }
        
    except Exception as exc:
        update_animation_status(animation_id, "failed")
        raise self.retry(exc=exc, countdown=120, max_retries=2)
```

## 8. 部署架构

### 8.1 Docker配置

#### Dockerfile
```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    libffi-dev \
    libssl-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements/ ./requirements/

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements/production.txt

# 复制应用代码
COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini ./

# 创建非root用户
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# 健康检查
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

#### Docker Compose配置
```yaml
# docker-compose.yml
version: '3.8'

services:
  # FastAPI应用
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: drawing-api
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@postgres:5432/drawing_db
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=minioadmin
      - MINIO_SECRET_KEY=minioadmin
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - SMS_ACCESS_KEY=${SMS_ACCESS_KEY}
      - SMS_SECRET_KEY=${SMS_SECRET_KEY}
    depends_on:
      - postgres
      - redis
      - minio
    volumes:
      - ./backend/app:/app/app
      - ./backend/logs:/app/logs
    networks:
      - drawing-network

  # Celery Worker
  celery-worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: drawing-celery
    restart: unless-stopped
    command: celery -A app.workers.config worker --loglevel=info --concurrency=4
    environment:
      - DATABASE_URL=postgresql://user:password@postgres:5432/drawing_db
      - REDIS_URL=redis://redis:6379/0
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - postgres
      - redis
    volumes:
      - ./backend/app:/app/app
    networks:
      - drawing-network

  # Celery Beat (定时任务)
  celery-beat:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: drawing-beat
    restart: unless-stopped
    command: celery -A app.workers.config beat --loglevel=info
    environment:
      - REDIS_URL=redis://redis:6379/0
      - DATABASE_URL=postgresql://user:password@postgres:5432/drawing_db
    depends_on:
      - postgres
      - redis
    networks:
      - drawing-network

  # PostgreSQL数据库
  postgres:
    image: postgres:15-alpine
    container_name: drawing-postgres
    restart: unless-stopped
    environment:
      - POSTGRES_DB=drawing_db
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backend/scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"
    networks:
      - drawing-network

  # Redis缓存
  redis:
    image: redis:7-alpine
    container_name: drawing-redis
    restart: unless-stopped
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    networks:
      - drawing-network

  # MinIO对象存储
  minio:
    image: minio/minio:latest
    container_name: drawing-minio
    restart: unless-stopped
    command: server /data --console-address ":9001"
    environment:
      - MINIO_ROOT_USER=minioadmin
      - MINIO_ROOT_PASSWORD=minioadmin
    volumes:
      - minio_data:/data
    ports:
      - "9000:9000"
      - "9001:9001"
    networks:
      - drawing-network

  # Nginx反向代理
  nginx:
    image: nginx:alpine
    container_name: drawing-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - ./logs/nginx:/var/log/nginx
    depends_on:
      - api
    networks:
      - drawing-network

volumes:
  postgres_data:
  redis_data:
  minio_data:

networks:
  drawing-network:
    driver: bridge
```

### 8.2 生产环境部署

#### Kubernetes配置
```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: drawing-api
  namespace: drawing-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: drawing-api
  template:
    metadata:
      labels:
        app: drawing-api
    spec:
      containers:
      - name: api
        image: your-registry/drawing-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: drawing-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: drawing-secrets
              key: redis-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: drawing-api-service
  namespace: drawing-app
spec:
  selector:
    app: drawing-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: ClusterIP
```

## 9. 性能优化

### 9.1 缓存策略

```python
# app/core/cache.py
from functools import wraps
from typing import Optional
import redis
import json
import hashlib

class CacheService:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.default_ttl = 3600  # 1小时
    
    def cache_key(self, prefix: str, params: dict) -> str:
        """生成缓存键"""
        params_str = json.dumps(params, sort_keys=True)
        params_hash = hashlib.md5(params_str.encode()).hexdigest()
        return f"{prefix}:{params_hash}"
    
    def cache_result(self, prefix: str, ttl: Optional[int] = None):
        """缓存装饰器"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # 生成缓存键
                cache_key = self.cache_key(prefix, kwargs)
                
                # 尝试从缓存获取
                cached_result = await self.redis.get(cache_key)
                if cached_result:
                    return json.loads(cached_result)
                
                # 执行函数
                result = await func(*args, **kwargs)
                
                # 存入缓存
                await self.redis.setex(
                    cache_key,
                    ttl or self.default_ttl,
                    json.dumps(result, default=str)
                )
                
                return result
            return wrapper
        return decorator
    
    async def invalidate_pattern(self, pattern: str):
        """清除匹配模式的缓存"""
        keys = await self.redis.keys(pattern)
        if keys:
            await self.redis.delete(*keys)
```

### 9.2 数据库优化

```python
# app/db/optimization.py
from sqlalchemy import Index
from sqlalchemy.event import listens_for

# 数据库连接池优化
ENGINE_CONFIG = {
    "pool_size": 20,
    "max_overflow": 40,
    "pool_pre_ping": True,
    "pool_recycle": 3600,
    "echo": False
}

# 查询优化装饰器
def optimize_query(func):
    """查询优化装饰器"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # 添加查询提示
        session = kwargs.get('db')
        if session:
            # 设置查询超时
            await session.execute(
                text("SET statement_timeout = '30s'")
            )
        
        result = await func(*args, **kwargs)
        return result
    return wrapper

# 索引优化建议
OPTIMIZATION_INDEXES = [
    "CREATE INDEX CONCURRENTLY idx_drawings_user_created ON drawings(user_id, created_at DESC)",
    "CREATE INDEX CONCURRENTLY idx_animations_user_status ON animations(user_id, status)",
    "CREATE INDEX CONCURRENTLY idx_ai_analyses_confidence ON ai_analyses(confidence_score DESC) WHERE confidence_score > 0.8"
]
```

### 9.3 API限流

```python
# app/core/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# 限流配置
RATE_LIMITS = {
    "auth": {
        "send_sms": "5 per hour",
        "login": "10 per minute"
    },
    "upload": {
        "presigned_url": "20 per minute",
        "complete": "10 per minute"
    },
    "ai": {
        "analyze": "5 per minute",
        "generate": "3 per minute"
    }
}

# 使用示例
@router.post("/auth/send-sms-code")
@limiter.limit(RATE_LIMITS["auth"]["send_sms"])
async def send_sms_code(request: Request, phone: str):
    # 发送短信验证码逻辑
    pass
```

## 10. 监控和日志

### 10.1 应用监控

```python
# app/core/monitoring.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from prometheus_client import Counter, Histogram, Gauge
import time
import logging

# Prometheus指标
request_count = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
request_duration = Histogram('http_request_duration_seconds', 'HTTP request duration')
active_users = Gauge('active_users_total', 'Total active users')
ai_analysis_duration = Histogram('ai_analysis_duration_seconds', 'AI analysis duration')

# Sentry配置
def init_sentry():
    sentry_sdk.init(
        dsn=os.getenv("SENTRY_DSN"),
        integrations=[
            FastApiIntegration(),
            SqlalchemyIntegration(),
        ],
        traces_sample_rate=0.1,
        profiles_sample_rate=0.1,
    )

# 日志配置
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/app.log'),
            logging.StreamHandler()
        ]
    )

# 监控装饰器
def monitor_performance(func_name: str):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                
                # 记录成功指标
                duration = time.time() - start_time
                if func_name == "ai_analysis":
                    ai_analysis_duration.observe(duration)
                
                return result
                
            except Exception as e:
                # 记录错误指标
                logging.error(f"Function {func_name} failed: {str(e)}")
                raise
                
        return wrapper
    return decorator
```

### 10.2 健康检查

```python
# app/api/v1/health.py
from fastapi import APIRouter, Depends
from sqlalchemy import text
from app.db.session import get_db
import redis

router = APIRouter()

@router.get("/health")
async def health_check():
    """基础健康检查"""
    return {"status": "healthy", "service": "drawing-api"}

@router.get("/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """就绪检查 - 包含数据库连接"""
    try:
        # 检查数据库连接
        db.execute(text("SELECT 1"))
        
        # 检查Redis连接
        redis_client = redis.from_url(settings.REDIS_URL)
        redis_client.ping()
        
        return {"status": "ready", "checks": {"database": "ok", "redis": "ok"}}
        
    except Exception as e:
        return {"status": "not_ready", "error": str(e)}

@router.get("/metrics")
async def metrics():
    """Prometheus指标端点"""
    from prometheus_client import generate_latest
    return Response(generate_latest(), media_type="text/plain")
```

## 11. 安全策略

### 11.1 认证安全

```python
# app/core/security.py
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
import secrets

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class SecurityManager:
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        self.refresh_token_expire_days = 7
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=self.access_token_expire_minutes))
        to_encode.update({"exp": expire, "type": "access"})
        
        # 添加JWT ID防止重放攻击
        to_encode.update({"jti": secrets.token_urlsafe(16)})
        
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str, token_type: str = "access") -> Optional[dict]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # 验证token类型
            if payload.get("type") != token_type:
                return None
            
            # 验证过期时间
            exp = payload.get("exp")
            if exp is None or datetime.utcnow() > datetime.fromtimestamp(exp):
                return None
            
            return payload
            
        except JWTError:
            return None
    
    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
```

### 11.2 输入验证

```python
# app/core/validators.py
import re
from typing import Optional
from pydantic import validator

class InputValidator:
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """验证手机号格式"""
        pattern = r'^1[3-9]\d{9}$'
        return bool(re.match(pattern, phone))
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """验证邮箱格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
        """验证文件扩展名"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """清理文件名"""
        # 移除路径分隔符
        filename = filename.replace('/', '').replace('\\', '')
        # 只允许字母、数字、点和下划线
        filename = re.sub(r'[^\w\.]', '_', filename)
        return filename[:100]  # 限制长度

# Pydantic模型验证
from pydantic import BaseModel, validator

class DrawingCreate(BaseModel):
    title: str
    child_age: int
    description: Optional[str] = None
    
    @validator('title')
    def validate_title(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('标题不能为空')
        if len(v) > 200:
            raise ValueError('标题长度不能超过200字符')
        return v.strip()
    
    @validator('child_age')
    def validate_age(cls, v):
        if v < 0 or v > 18:
            raise ValueError('年龄必须在0-18岁之间')
        return v
```

## 总结

本技术架构文档提供了完整的Python FastAPI后端解决方案，包括：

1. **完整的系统架构**：前后端分离，微服务架构
2. **详细的API设计**：RESTful API，包含认证、文件上传、AI分析、动画生成等
3. **完善的数据模型**：PostgreSQL数据库设计，支持复杂业务逻辑
4. **AI工作流集成**：LangChain + LangGraph实现智能分析
5. **异步任务处理**：Celery处理耗时的AI分析和动画生成任务
6. **容器化部署**：Docker + Kubernetes支持，易于扩展
7. **性能优化**：缓存策略、数据库优化、API限流
8. **监控告警**：Prometheus + Grafana + Sentry
9. **安全策略**：JWT认证、输入验证、安全防护

该架构具有高可用、高性能、易扩展的特点，能够支撑大规模用户访问和复杂的AI处理需求。