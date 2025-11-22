import os
import sys
from typing import List, Optional, Dict, Any
from pydantic import validator, Field
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """应用配置 - 支持多环境"""
    
    # 环境配置
    APP_ENV: str = Field(default="development", description="应用环境")
    
    # 基础配置
    DEBUG: bool = Field(default=False, description="调试模式")
    HOST: str = Field(default="0.0.0.0", description="主机地址")
    PORT: int = Field(default=8000, description="端口号")
    
    # 数据库配置
    DATABASE_URL: str = Field(..., description="数据库连接字符串")
    DB_SCHEMA: str = Field(default="public", description="数据库模式")
    DATABASE_POOL_SIZE: int = Field(default=20, description="数据库连接池大小")
    DATABASE_MAX_OVERFLOW: int = Field(default=40, description="数据库连接池最大溢出")
    
    # Redis配置
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis连接字符串")
    REDIS_POOL_SIZE: int = Field(default=50, description="Redis连接池大小")
    
    # JWT配置
    SECRET_KEY: str = Field(..., description="JWT密钥")
    ALGORITHM: str = Field(default="HS256", description="JWT算法")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="访问令牌过期时间（分钟）")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="刷新令牌过期时间（天）")
    
    # OpenAI配置
    OPENAI_API_KEY: str = Field(default="", description="OpenAI API密钥")
    OPENAI_MODEL: str = Field(default="gpt-4-vision-preview", description="OpenAI模型")
    OPENAI_MAX_TOKENS: int = Field(default=2000, description="OpenAI最大令牌数")
    OPENAI_TEMPERATURE: float = Field(default=0.7, description="OpenAI温度参数")
    
    # 大模型配置（支持多模型）
    LLM_PROVIDER: str = Field(default="openai", description="大模型提供商")
    LLM_MODEL_NAME: str = Field(default="gpt-4.1", description="大模型名称")
    LLM_API_KEY: str = Field(default="", description="大模型API密钥")
    LLM_BASE_URL: str = Field(default="https://yaiapix.ymxmht.cn/v1", description="大模型API基础URL")
    LLM_TEMPERATURE: float = Field(default=0.0, description="大模型温度参数")
    LLM_MAX_TOKENS: int = Field(default=2000, description="大模型最大令牌数")
    
    # 文件上传配置
    MAX_FILE_SIZE: int = Field(default=10485760, description="最大文件大小（字节）")
    ALLOWED_EXTENSIONS: List[str] = Field(
        default=["jpg", "jpeg", "png", "gif", "webp"],
        description="允许的文件扩展名"
    )
    ALLOWED_IMAGE_TYPES: List[str] = Field(
        default=["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"],
        description="允许的图片MIME类型"
    )
    UPLOAD_DIR: str = Field(default="uploads/", description="上传目录")
    CDN_BASE_URL: str = Field(default="", description="CDN基础URL")
    
    # Celery配置
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/1", description="Celery代理URL")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/2", description="Celery结果后端URL")
    
    # CORS配置
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="CORS允许的源"
    )
    
    # 安全配置
    ALLOWED_HOSTS: List[str] = Field(
        default=["localhost", "127.0.0.1", "0.0.0.0"],
        description="允许的主机"
    )
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, description="每分钟速率限制")
    
    # 日志配置
    LOG_LEVEL: str = Field(default="INFO", description="日志级别")
    LOG_FORMAT: str = Field(default="json", description="日志格式")
    LOG_FILE_PATH: str = Field(default="logs/app.log", description="日志文件路径")
    
    # 监控配置
    SENTRY_DSN: Optional[str] = Field(default=None, description="Sentry DSN")
    METRICS_ENABLED: bool = Field(default=True, description="是否启用指标")
    PROMETHEUS_PORT: int = Field(default=9090, description="Prometheus端口")
    
    # 短信服务配置
    SMS_PROVIDER: str = Field(default="mock", description="短信服务提供商")
    SMS_ACCESS_KEY_ID: str = Field(default="", description="短信服务AccessKey ID")
    SMS_ACCESS_SECRET: str = Field(default="", description="短信服务AccessKey Secret")
    SMS_SIGN_NAME: str = Field(default="AI绘画", description="短信签名")
    SMS_TEMPLATE_CODE: str = Field(default="SMS_123456789", description="短信模板代码")
    
    # 存储配置
    STORAGE_TYPE: str = Field(default="local", description="存储类型")
    STORAGE_BUCKET: str = Field(default="ai-children-drawing", description="存储桶名称")
    STORAGE_REGION: str = Field(default="us-east-1", description="存储区域")
    
    @validator("SECRET_KEY", pre=True)
    def validate_secret_key(cls, v: str) -> str:
        if v and len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v
    
    @validator("OPENAI_API_KEY", pre=True)
    def validate_openai_key(cls, v: str, values) -> str:
        if not v and values.get("APP_ENV") == "production":
            raise ValueError("OPENAI_API_KEY is required in production")
        return v
    
    @validator("LLM_API_KEY", pre=True)
    def validate_llm_key(cls, v: str, values) -> str:
        if not v and values.get("APP_ENV") == "production":
            raise ValueError("LLM_API_KEY is required in production")
        return v
    
    @validator("DATABASE_URL", pre=True)
    def validate_database_url(cls, v: str) -> str:
        if not (v.startswith("postgresql") or v.startswith("sqlite")):
            raise ValueError("DATABASE_URL must be a PostgreSQL or SQLite connection string")
        return v
    
    @validator("APP_ENV", pre=True)
    def validate_app_env(cls, v: str) -> str:
        allowed_envs = ["development", "testing", "production"]
        if v not in allowed_envs:
            raise ValueError(f"APP_ENV must be one of {allowed_envs}")
        return v
    
    @validator("CORS_ORIGINS", pre=True)
    def validate_cors_origins(cls, v) -> List[str]:
        if isinstance(v, str):
            # 处理字符串格式的列表
            import json
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [v]
        return v
    
    class Config:
        env_file_encoding = "utf-8"
        case_sensitive = True
        
    @classmethod
    def load_from_file(cls, env_file: str) -> "Settings":
        """从指定的环境文件加载配置"""
        if not os.path.exists(env_file):
            raise FileNotFoundError(f"Environment file not found: {env_file}")
        
        # 使用 pydantic 的 env_file 功能加载配置
        return cls(_env_file=env_file, _env_file_encoding="utf-8")


def get_settings(env: str = None) -> Settings:
    """获取指定环境的配置"""
    if env is None:
        env = os.getenv("APP_ENV", "development")
    
    # 获取配置文件路径
    config_dir = Path(__file__).parent.parent.parent / "config"
    env_file = config_dir / f"{env}.env"
    
    if not env_file.exists():
        # 如果指定的环境文件不存在，检查根目录的.env文件
        root_env_file = Path(__file__).parent.parent.parent / ".env"
        if root_env_file.exists():
            return Settings(_env_file=str(root_env_file), APP_ENV=env)
        
        # 如果都没有，使用默认配置
        print(f"Warning: Environment file {env_file} not found, using default configuration")
        # 提供默认配置值
        return Settings(
            APP_ENV=env,
            DATABASE_URL="postgresql+asyncpg://zxy:squall333@localhost:5432/draw",
            SECRET_KEY="default-secret-key-change-this-in-production-minimum-32-chars"
        )
    
    # 从文件加载配置
    return Settings.load_from_file(str(env_file))


# 全局配置实例（根据当前环境变量创建）
current_env = os.getenv("APP_ENV", "development")
settings = get_settings(current_env)