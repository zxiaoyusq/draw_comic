#!/usr/bin/env python3
"""测试环境配置切换"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.config import get_settings

def test_environment(env_name):
    """测试指定环境的配置"""
    print(f"\n=== 测试 {env_name} 环境 ===")
    
    # 设置环境变量
    os.environ["APP_ENV"] = env_name
    
    # 获取配置
    settings = get_settings(env_name)
    
    print(f"环境名称: {settings.APP_ENV}")
    print(f"调试模式: {settings.DEBUG}")
    print(f"主机地址: {settings.HOST}")
    print(f"端口: {settings.PORT}")
    print(f"数据库: {settings.DATABASE_URL}")
    print(f"数据库模式: {settings.DB_SCHEMA}")
    print(f"日志级别: {settings.LOG_LEVEL}")
    print(f"CORS源: {settings.CORS_ORIGINS}")
    
    return settings

if __name__ == "__main__":
    # 测试所有环境
    environments = ["development", "testing", "production"]
    
    for env in environments:
        try:
            test_environment(env)
        except Exception as e:
            print(f"测试 {env} 环境失败: {e}")
    
    print("\n=== 环境测试完成 ===")