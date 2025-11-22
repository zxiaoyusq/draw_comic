#!/usr/bin/env python3
"""
环境配置管理工具
用于切换不同的运行环境配置
"""

import os
import sys
import shutil
import argparse
from pathlib import Path
from typing import List, Optional

# 配置目录
CONFIG_DIR = Path(__file__).parent / "config"
ENV_FILES = {
    "development": "development.env",
    "testing": "testing.env", 
    "production": "production.env"
}

def list_environments():
    """列出所有可用的环境"""
    print("可用的环境配置:")
    for env, filename in ENV_FILES.items():
        file_path = CONFIG_DIR / filename
        if file_path.exists():
            print(f"  ✓ {env:12} - {filename}")
        else:
            print(f"  ✗ {env:12} - {filename} (缺失)")

def show_current_env():
    """显示当前环境"""
    current_env = os.environ.get("APP_ENV", "development")
    print(f"当前环境: {current_env}")
    
    # 检查当前环境的配置文件
    env_file = CONFIG_DIR / ENV_FILES.get(current_env, "development.env")
    if env_file.exists():
        print(f"配置文件: {env_file}")
        
        # 显示关键配置信息
        try:
            with open(env_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print("\n关键配置:")
                for line in lines[:15]:  # 显示前15行
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if any(key in line for key in ['DATABASE_URL', 'DEBUG', 'HOST', 'PORT']):
                            print(f"  {line}")
        except Exception as e:
            print(f"读取配置文件失败: {e}")
    else:
        print(f"配置文件不存在: {env_file}")

def switch_environment(env: str, copy_to_root: bool = True):
    """切换到指定环境"""
    if env not in ENV_FILES:
        print(f"错误: 不支持的环境 '{env}'")
        print(f"支持的环境: {', '.join(ENV_FILES.keys())}")
        return False
    
    env_file = CONFIG_DIR / ENV_FILES[env]
    if not env_file.exists():
        print(f"错误: 配置文件不存在: {env_file}")
        return False
    
    # 设置环境变量
    os.environ["APP_ENV"] = env
    
    if copy_to_root:
        # 复制配置文件到项目根目录
        root_env_file = Path(__file__).parent / ".env"
        try:
            shutil.copy2(env_file, root_env_file)
            print(f"✓ 已切换到 {env} 环境")
            print(f"✓ 配置文件已复制到: {root_env_file}")
            
            # 创建环境标记文件
            env_marker = Path(__file__).parent / ".current_env"
            with open(env_marker, 'w', encoding='utf-8') as f:
                f.write(env)
            
            return True
        except Exception as e:
            print(f"✗ 复制配置文件失败: {e}")
            return False
    else:
        print(f"✓ 已切换到 {env} 环境 (仅设置环境变量)")
        return True

def create_env_template(env: str):
    """创建环境配置模板"""
    if env in ENV_FILES:
        print(f"环境 '{env}' 已存在")
        return
    
    template_content = f"""# {env} 环境配置
APP_ENV={env}
DEBUG=true
HOST=0.0.0.0
PORT=8000

# 数据库配置
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/database_name
DB_SCHEMA=draw

# Redis配置
REDIS_URL=redis://localhost:6379/0

# JWT配置
SECRET_KEY=your-secret-key-minimum-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS配置
CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]

# 日志配置
LOG_LEVEL=INFO
LOG_FORMAT=json

# OpenAI配置
OPENAI_API_KEY=your-openai-api-key

# 文件上传配置
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=jpg,jpeg,png,gif,webp

# 短信服务配置
SMS_PROVIDER=mock
SMS_ACCESS_KEY_ID=your-access-key
SMS_ACCESS_SECRET=your-access-secret
SMS_SIGN_NAME=AI绘画
SMS_TEMPLATE_CODE=SMS_123456789

# 存储配置
STORAGE_TYPE=local
STORAGE_BUCKET=ai-children-drawing
STORAGE_REGION=us-east-1

# 监控配置
SENTRY_DSN=
PROMETHEUS_PORT=9090
"""
    
    env_file = CONFIG_DIR / f"{env}.env"
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(template_content)
        print(f"✓ 已创建环境配置模板: {env_file}")
        print(f"请编辑该文件并修改相关配置")
    except Exception as e:
        print(f"✗ 创建模板失败: {e}")

def validate_env_file(env: str) -> bool:
    """验证环境配置文件"""
    if env not in ENV_FILES:
        print(f"错误: 不支持的环境 '{env}'")
        return False
    
    env_file = CONFIG_DIR / ENV_FILES[env]
    if not env_file.exists():
        print(f"错误: 配置文件不存在: {env_file}")
        return False
    
    try:
        # 简单的配置验证
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
        required_keys = ['DATABASE_URL', 'SECRET_KEY', 'APP_ENV']
        missing_keys = []
        
        for key in required_keys:
            if key not in content:
                missing_keys.append(key)
        
        if missing_keys:
            print(f"✗ 配置文件缺少必需的配置项: {', '.join(missing_keys)}")
            return False
        
        # 检查SECRET_KEY长度
        if 'SECRET_KEY' in content:
            lines = content.split('\n')
            for line in lines:
                if line.startswith('SECRET_KEY=') and len(line.split('=')[1]) < 32:
                    print("⚠️  WARNING: SECRET_KEY 长度小于32个字符，建议设置更长的密钥")
        
        print(f"✓ 配置文件验证通过: {env_file}")
        return True
        
    except Exception as e:
        print(f"✗ 验证配置文件失败: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="环境配置管理工具")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # list 命令
    subparsers.add_parser("list", help="列出所有可用环境")
    
    # current 命令
    subparsers.add_parser("current", help="显示当前环境")
    
    # switch 命令
    switch_parser = subparsers.add_parser("switch", help="切换到指定环境")
    switch_parser.add_argument("env", choices=list(ENV_FILES.keys()), help="目标环境")
    switch_parser.add_argument("--no-copy", action="store_true", help="仅设置环境变量，不复制文件")
    
    # create 命令
    create_parser = subparsers.add_parser("create", help="创建新的环境配置模板")
    create_parser.add_argument("env", help="新环境名称")
    
    # validate 命令
    validate_parser = subparsers.add_parser("validate", help="验证环境配置文件")
    validate_parser.add_argument("env", choices=list(ENV_FILES.keys()), help="要验证的环境")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == "list":
        list_environments()
    elif args.command == "current":
        show_current_env()
    elif args.command == "switch":
        switch_environment(args.env, not args.no_copy)
    elif args.command == "create":
        create_env_template(args.env)
    elif args.command == "validate":
        validate_env_file(args.env)

if __name__ == "__main__":
    main()