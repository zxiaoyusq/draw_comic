# 环境配置管理指南

本系统支持多环境配置管理，可以轻松切换开发、测试和生产环境。

## 快速开始

### 1. 查看当前环境
```bash
python env_manager.py current
```

### 2. 列出所有可用环境
```bash
python env_manager.py list
```

### 3. 切换环境
```bash
# 切换到开发环境
python env_manager.py switch development

# 切换到测试环境
python env_manager.py switch testing

# 切换到生产环境
python env_manager.py switch production
```

### 4. 验证环境配置
```bash
python env_manager.py validate development
```

## 环境配置说明

### 开发环境 (development)
- **数据库**: 本地 PostgreSQL (`postgresql+asyncpg://zxy:squall333@localhost:5432/draw`)
- **调试模式**: 开启
- **日志级别**: INFO
- **CORS**: 允许本地开发端口
- **短信服务**: 模拟服务
- **文件存储**: 本地存储

### 测试环境 (testing)
- **数据库**: 独立测试数据库
- **调试模式**: 开启
- **日志级别**: DEBUG
- **CORS**: 允许所有来源
- **令牌过期**: 较短时间（便于测试）
- **文件存储**: 独立测试目录

### 生产环境 (production)
- **数据库**: 生产数据库（需要配置）
- **调试模式**: 关闭
- **日志级别**: WARNING
- **CORS**: 严格限制
- **短信服务**: 真实服务
- **文件存储**: 云存储（S3）

## 配置文件结构

```
backend/
├── config/
│   ├── development.env    # 开发环境配置
│   ├── testing.env       # 测试环境配置
│   ├── production.env    # 生产环境配置
├── env_manager.py        # 环境管理工具
└── app/
    └── core/
        └── config.py     # 配置类
```

## 环境变量说明

### 基础配置
```bash
APP_ENV=development          # 应用环境
debug=true                   # 调试模式
HOST=0.0.0.0                # 主机地址
PORT=8000                   # 端口号
```

### 数据库配置
```bash
DATABASE_URL=postgresql+asyncpg://user:password@host:port/database
DB_SCHEMA=draw              # 数据库模式
```

### JWT配置
```bash
SECRET_KEY=your-secret-key  # JWT密钥（至少32字符）
ALGORITHM=HS256             # 加密算法
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### 安全配置
```bash
CORS_ORIGINS=["http://localhost:3000"]  # CORS允许的源
SMS_PROVIDER=mock                        # 短信服务提供商
```

## 自定义环境配置

### 1. 创建新的环境配置
```bash
python env_manager.py create staging
```

### 2. 编辑配置文件
```bash
# 编辑新创建的环境配置
vim config/staging.env
```

### 3. 使用新环境
```bash
# 切换到新环境
python env_manager.py switch staging

# 或者通过环境变量
export APP_ENV=staging
python main.py
```

## 环境切换最佳实践

1. **开发环境**: 日常开发使用，开启调试模式
2. **测试环境**: 自动化测试和手动测试
3. **预发布环境**: 模拟生产环境进行最终测试
4. **生产环境**: 正式部署环境

## 注意事项

1. **密钥安全**: 生产环境的密钥必须保密，长度至少32字符
2. **数据库安全**: 生产环境数据库连接信息要妥善保管
3. **CORS配置**: 生产环境要严格控制允许的域名
4. **日志级别**: 生产环境建议使用WARNING级别
5. **调试模式**: 生产环境必须关闭调试模式

## 故障排除

### 环境切换失败
```bash
# 检查配置文件是否存在
ls -la config/

# 验证配置文件格式
python env_manager.py validate development
```

### 数据库连接失败
```bash
# 检查数据库连接字符串
python -c "from app.core.config import settings; print(settings.DATABASE_URL)"

# 测试数据库连接
python test_postgres_simple.py
```

### 配置不生效
```bash
# 检查当前环境
cat .current_env

# 重新加载配置
python env_manager.py switch development
```