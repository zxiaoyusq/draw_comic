## 1. 架构设计

```mermaid
graph TD
  A[用户移动端] --> B[React Native应用]
  B --> C[API网关]
  C --> D[用户服务]
  C --> E[AI识别服务]
  C --> F[动画生成服务]
  C --> G[语音合成服务]
  
  D --> H[Supabase数据库]
  E --> I[AI模型服务]
  F --> J[动画渲染引擎]
  G --> K[TTS服务]
  
  subgraph "前端层"
    B
  end
  
  subgraph "后端服务层"
    C
    D
    E
    F
    G
  end
  
  subgraph "数据存储层"
    H
    L[对象存储]
  end
  
  subgraph "AI能力层"
    I
    J
    K
  end
```

## 2. 技术描述

- **移动端**：React Native@0.72 + TypeScript + Native Modules
- **后端服务**：Node.js@18 + Express@4 + TypeScript
- **数据库**：Supabase (PostgreSQL@15)
- **对象存储**：Supabase Storage
- **AI服务**：Python@3.13 + FastAPI + TensorFlow/PyTorch
- **缓存**：Redis@7
- **消息队列**：Bull Queue + Redis

## 3. 路由定义

| 路由 | 用途 |
|------|------|
| / | 首页，展示作品轮播和快速上传入口 |
| /upload | 上传页面，拍照和相册选择 |
| /ai-process | AI识别页面，显示处理进度和结果 |
| /animation-edit | 动画编辑页面，分镜预览和参数调整 |
| /gallery | 作品库页面，历史作品管理 |
| /profile | 个人中心，用户设置和子账号管理 |
| /login | 登录页面，手机号验证 |
| /register | 注册页面，用户信息录入 |

## 4. API定义

### 4.1 用户认证API

```
POST /api/auth/login
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| phone | string | 是 | 手机号 |
| code | string | 是 | 短信验证码 |

响应参数：
| 参数名 | 类型 | 描述 |
|--------|------|------|
| token | string | JWT访问令牌 |
| refreshToken | string | 刷新令牌 |
| user | object | 用户信息 |

### 4.2 文件上传API

```
POST /api/upload/drawing
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| file | file | 是 | 绘画图片文件 |
| title | string | 是 | 作品标题 |
| childAge | number | 是 | 孩子年龄 |
| description | string | 否 | 作品描述 |

响应参数：
| 参数名 | 类型 | 描述 |
|--------|------|------|
| uploadId | string | 上传ID |
| fileUrl | string | 文件访问URL |
| status | string | 处理状态 |

### 4.3 AI识别API

```
POST /api/ai/analyze
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| uploadId | string | 是 | 上传ID |
| imageUrl | string | 是 | 图片URL |

响应参数：
| 参数名 | 类型 | 描述 |
|--------|------|------|
| analysisId | string | 分析ID |
| characters | array | 识别的角色列表 |
| scenes | array | 识别的场景元素 |
| confidence | number | 识别置信度 |

### 4.4 动画生成API

```
POST /api/animation/generate
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| analysisId | string | 是 | AI分析ID |
| style | string | 是 | 动画风格 |
| duration | number | 是 | 动画时长(秒) |
| voiceType | string | 否 | 配音类型 |

响应参数：
| 参数名 | 类型 | 描述 |
|--------|------|------|
| animationId | string | 动画ID |
| videoUrl | string | 动画视频URL |
| thumbnailUrl | string | 缩略图URL |
| status | string | 生成状态 |

## 5. 服务器架构图

```mermaid
graph TD
  A[客户端请求] --> B[API网关]
  B --> C[认证中间件]
  C --> D[控制器层]
  D --> E[服务层]
  E --> F[数据访问层]
  F --> G[(数据库)]
  
  E --> H[AI服务客户端]
  E --> I[存储服务客户端]
  
  H --> J[AI服务集群]
  I --> K[对象存储服务]
  
  subgraph "API层"
    B
    C
  end
  
  subgraph "业务逻辑层"
    D
    E
  end
  
  subgraph "数据层"
    F
    G
  end
  
  subgraph "外部服务"
    J
    K
  end
```

## 6. 数据模型

### 6.1 实体关系图

```mermaid
erDiagram
  USER ||--o{ DRAWING : uploads
  USER ||--o{ CHILD_PROFILE : manages
  USER ||--o{ ANIMATION : creates
  DRAWING ||--|| AI_ANALYSIS : has_one
  DRAWING ||--o{ ANIMATION : generates
  ANIMATION ||--o{ VOICE_OVER : contains

  USER {
    uuid id PK
    string phone UK
    string email
    string nickname
    string avatar_url
    string membership_type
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
  }

  DRAWING {
    uuid id PK
    uuid user_id FK
    uuid child_id FK
    string title
    string image_url
    json metadata
    string status
    timestamp created_at
  }

  AI_ANALYSIS {
    uuid id PK
    uuid drawing_id FK
    json characters
    json scenes
    json elements
    float confidence_score
    timestamp analyzed_at
  }

  ANIMATION {
    uuid id PK
    uuid drawing_id FK
    uuid user_id FK
    string video_url
    string thumbnail_url
    json settings
    integer duration
    string status
    timestamp created_at
  }

  VOICE_OVER {
    uuid id PK
    uuid animation_id FK
    string voice_type
    string text_content
    string audio_url
    boolean is_ai_generated
    timestamp created_at
  }
```

### 6.2 数据定义语言

用户表(users)
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  phone VARCHAR(20) UNIQUE NOT NULL,
  email VARCHAR(255),
  nickname VARCHAR(100) NOT NULL,
  avatar_url TEXT,
  membership_type VARCHAR(20) DEFAULT 'free' CHECK (membership_type IN ('free', 'premium', 'enterprise')),
  usage_count INTEGER DEFAULT 0,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_membership ON users(membership_type);
```

绘画作品表(drawings)
```sql
CREATE TABLE drawings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  child_id UUID REFERENCES child_profiles(id) ON DELETE SET NULL,
  title VARCHAR(200) NOT NULL,
  image_url TEXT NOT NULL,
  description TEXT,
  metadata JSONB DEFAULT '{}',
  status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_drawings_user_id ON drawings(user_id);
CREATE INDEX idx_drawings_status ON drawings(status);
CREATE INDEX idx_drawings_created_at ON drawings(created_at DESC);
```

AI分析结果表(ai_analyses)
```sql
CREATE TABLE ai_analyses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  drawing_id UUID UNIQUE NOT NULL REFERENCES drawings(id) ON DELETE CASCADE,
  characters JSONB DEFAULT '[]',
  scenes JSONB DEFAULT '[]',
  elements JSONB DEFAULT '[]',
  confidence_score FLOAT CHECK (confidence_score >= 0 AND confidence_score <= 1),
  processing_time INTEGER,
  error_message TEXT,
  analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_ai_analyses_drawing_id ON ai_analyses(drawing_id);
CREATE INDEX idx_ai_analyses_confidence ON ai_analyses(confidence_score DESC);
```

动画作品表(animations)
```sql
CREATE TABLE animations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  drawing_id UUID NOT NULL REFERENCES drawings(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  video_url TEXT,
  thumbnail_url TEXT,
  settings JSONB DEFAULT '{}',
  duration INTEGER DEFAULT 0,
  file_size BIGINT,
  status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_animations_user_id ON animations(user_id);
CREATE INDEX idx_animations_drawing_id ON animations(drawing_id);
CREATE INDEX idx_animations_status ON animations(status);
CREATE INDEX idx_animations_created_at ON animations(created_at DESC);
```

### 6.3 权限设置

```sql
-- 基础权限设置
GRANT SELECT ON users TO anon;
GRANT SELECT ON drawings TO anon;
GRANT SELECT ON animations TO anon;

-- 认证用户权限
GRANT ALL PRIVILEGES ON users TO authenticated;
GRANT ALL PRIVILEGES ON drawings TO authenticated;
GRANT ALL PRIVILEGES ON ai_analyses TO authenticated;
GRANT ALL PRIVILEGES ON animations TO authenticated;
GRANT ALL PRIVILEGES ON child_profiles TO authenticated;
GRANT ALL PRIVILEGES ON voice_overs TO authenticated;

-- RLS(行级安全)策略
ALTER TABLE drawings ENABLE ROW LEVEL SECURITY;
ALTER TABLE animations ENABLE ROW LEVEL SECURITY;
ALTER TABLE child_profiles ENABLE ROW LEVEL SECURITY;

-- 用户只能访问自己的数据
CREATE POLICY "用户只能查看自己的绘画作品" ON drawings
  FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "用户只能查看自己的动画作品" ON animations
  FOR ALL USING (auth.uid() = user_id);

CREATE POLICY "用户只能管理自己的孩子档案" ON child_profiles
  FOR ALL USING (auth.uid() = user_id);
```

## 7. 部署架构

### 7.1 开发环境
- **容器化**：Docker + Docker Compose
- **开发工具**：VS Code + Dev Containers
- **API文档**：Swagger/OpenAPI 3.0
- **测试框架**：Jest + React Testing Library

### 7.2 生产环境
- **云服务**：AWS/阿里云/腾讯云
- **容器编排**：Kubernetes
- **负载均衡**：Nginx + CDN
- **监控告警**：Prometheus + Grafana
- **日志收集**：ELK Stack (Elasticsearch + Logstash + Kibana)

### 7.3 性能指标
- **响应时间**：API响应时间 < 500ms
- **并发处理**：支持1000+并发用户
- **存储容量**：支持100万+绘画作品存储
- **AI处理**：单张图片识别时间 < 10秒
- **动画生成**：30秒动画生成时间 < 2分钟