from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import structlog

# 使用相对导入
from .api import api_router
from .core.config import settings
from .core.database import engine, SCHEMA_NAME
from .models import Base
from .utils.logger import setup_logging

# 设置结构化日志
setup_logging()
logger = structlog.get_logger()

# 记录当前环境信息
logger.info(f"Starting application in {settings.APP_ENV} environment")
logger.info(f"Debug mode: {settings.DEBUG}")
logger.info(f"Database: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'local'}")  # 隐藏敏感信息


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("Starting AI Children Drawing Backend Service")
    
    # 创建数据库表
    async with engine.begin() as conn:
        # 如果是PostgreSQL，先创建schema
        if settings.DATABASE_URL.startswith("postgresql"):
            try:
                from sqlalchemy import text
                await conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA_NAME}"))
                logger.info(f"Schema {SCHEMA_NAME} created or already exists")
            except Exception as e:
                logger.warning(f"Schema creation warning: {e}")
        
        # 创建所有表
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Database tables created successfully")
    
    yield
    
    # 关闭时执行
    logger.info("Shutting down AI Children Drawing Backend Service")


# 创建FastAPI应用
app = FastAPI(
    title=f"AI儿童绘画动画后端服务 ({settings.APP_ENV})",
    description="基于FastAPI + LangChain的儿童绘画AI分析服务",
    version="0.1.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan,
)

# 添加中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """添加请求ID用于追踪"""
    import uuid
    request_id = str(uuid.uuid4())
    
    # 绑定请求ID到日志上下文
    structlog.contextvars.bind_contextvars(request_id=request_id)
    
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "AI儿童绘画动画后端服务",
        "version": "0.1.0",
        "environment": settings.APP_ENV,
        "debug": settings.DEBUG,
        "docs": "/docs" if settings.DEBUG else None,
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "ai-children-drawing-backend",
        "version": "0.1.0",
        "environment": settings.APP_ENV,
        "debug": settings.DEBUG,
        "database": settings.DATABASE_URL.split('://')[0] if '://' in settings.DATABASE_URL else 'unknown'
    }


# 注册API路由
app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_config=None,  # 使用自定义日志配置
    )