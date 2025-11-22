import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import MetaData
import structlog
from app.core.config import settings

logger = structlog.get_logger()

# PostgreSQL schema配置
SCHEMA_NAME = settings.DB_SCHEMA or "draw"

# 创建基类
Base = declarative_base()

# 数据库引擎 - 支持SQLite和PostgreSQL
database_url = settings.DATABASE_URL
if database_url.startswith("sqlite"):
    # SQLite配置
    engine = create_async_engine(
        database_url,
        echo=settings.DEBUG,
        connect_args={"check_same_thread": False},
        pool_pre_ping=True,
    )
else:
    # PostgreSQL配置
    engine = create_async_engine(
        database_url,
        echo=settings.DEBUG,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_pre_ping=True,
        pool_recycle=3600,
    )
    
    # 为PostgreSQL设置schema
    if SCHEMA_NAME:
        Base.metadata.schema = SCHEMA_NAME

# 异步会话工厂
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Redis连接池
redis_pool = redis.ConnectionPool.from_url(
    settings.REDIS_URL,
    max_connections=settings.REDIS_POOL_SIZE,
    decode_responses=True,
)


async def get_db():
    """获取数据库会话"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database session error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_redis():
    """获取Redis连接"""
    async with redis.Redis(connection_pool=redis_pool) as redis_client:
        try:
            yield redis_client
        except Exception as e:
            logger.error(f"Redis connection error: {e}")
            raise


async def check_db_connection():
    """检查数据库连接"""
    try:
        async with AsyncSessionLocal() as session:
            from sqlalchemy import text
            await session.execute(text("SELECT 1"))
            logger.info("Database connection successful")
            return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


async def check_redis_connection():
    """检查Redis连接"""
    try:
        async with redis.Redis(connection_pool=redis_pool) as redis_client:
            await redis_client.ping()
            logger.info("Redis connection successful")
            return True
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        return False