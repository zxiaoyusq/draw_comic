# 多环境配置使用示例

## 快速开始

### 1. 查看当前环境配置
```bash
python env_manager.py current
```

### 2. 切换到测试环境
```bash
python env_manager.py switch testing
```

### 3. 启动应用（指定环境）
```bash
# 开发环境
python start_app.py --env development

# 测试环境
python start_app.py --env testing --port 8001

# 生产环境
python start_app.py --env production --no-reload
```

## 环境配置对比

| 配置项 | 开发环境 | 测试环境 | 生产环境 |
|--------|----------|----------|----------|
| DEBUG | true | true | false |
| 端口 | 8000 | 8001 | 8000 |
| 数据库 | draw | draw_test | prod_database |
| 日志级别 | INFO | DEBUG | WARNING |
| CORS | 本地端口 | * | 严格域名 |
| 短信服务 | mock | mock | aliyun |
| 存储 | local | local | s3 |

## 常用命令

### 环境管理
```bash
# 列出所有环境
python env_manager.py list

# 查看当前环境
python env_manager.py current

# 切换环境
python env_manager.py switch development

# 验证配置
python env_manager.py validate production
```

### 应用启动
```bash
# 开发环境（默认）
python start_app.py

# 指定环境和端口
python start_app.py --env testing --port 8001

# 生产环境（无重载）
python start_app.py --env production --no-reload

# 指定主机
python start_app.py --env development --host 127.0.0.1
```

### 环境测试
```bash
# 测试所有环境配置
python test_environments.py
```

## 配置文件示例

### 开发环境 (development.env)
```bash
APP_ENV=development
DEBUG=true
HOST=0.0.0.0
PORT=8000
DATABASE_URL=postgresql+asyncpg://zxy:squall333@localhost:5432/draw
DB_SCHEMA=draw
```

### 测试环境 (testing.env)
```bash
APP_ENV=testing
DEBUG=true
HOST=127.0.0.1
PORT=8001
DATABASE_URL=postgresql+asyncpg://zxy:squall333@localhost:5432/draw_test
DB_SCHEMA=draw
```

### 生产环境 (production.env)
```bash
APP_ENV=production
DEBUG=false
HOST=0.0.0.0
PORT=8000
DATABASE_URL=postgresql+asyncpg://prod_user:prod_password@prod-host:5432/prod_database
DB_SCHEMA=draw
```

## 环境变量优先级

1. 系统环境变量 (最高优先级)
2. 配置文件 (.env 文件)
3. 默认配置 (最低优先级)

## 最佳实践

1. **开发环境**: 开启调试模式，使用本地数据库
2. **测试环境**: 使用独立测试数据库，开启详细日志
3. **预发布环境**: 模拟生产环境配置
4. **生产环境**: 关闭调试模式，使用强密钥

## 故障排除

### 配置不生效
```bash
# 检查当前环境
cat .current_env

# 重新加载配置
python env_manager.py switch development
```

### 数据库连接失败
```bash
# 测试数据库连接
python test_postgres_simple.py

# 检查数据库配置
python -c "from app.core.config import settings; print(settings.DATABASE_URL)"
```

### 端口冲突
```bash
# 使用不同端口
python start_app.py --port 8002
```

## 安全提醒

1. **生产环境密钥**: 使用强密钥，长度至少32字符
2. **数据库安全**: 生产环境数据库连接信息要保密
3. **CORS配置**: 生产环境严格控制允许的域名
4. **调试模式**: 生产环境必须关闭调试模式