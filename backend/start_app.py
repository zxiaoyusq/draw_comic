#!/usr/bin/env python3
"""
应用启动脚本 - 支持多环境
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

def start_app(env: str = "development", host: str = None, port: int = None, reload: bool = True):
    """启动应用"""
    print(f"启动应用 - 环境: {env}")
    
    # 设置环境变量
    os.environ["APP_ENV"] = env
    
    # 构建uvicorn命令
    cmd = [
        "uvicorn",
        "app.main:app",
        "--host", host or "0.0.0.0",
        "--port", str(port or 8000),
    ]
    
    if reload:
        cmd.append("--reload")
    
    # 执行命令
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"启动失败: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n应用已停止")
        sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="AI儿童绘画动画后端服务")
    parser.add_argument("--env", choices=["development", "testing", "production"], 
                       default="development", help="运行环境")
    parser.add_argument("--host", default="0.0.0.0", help="主机地址")
    parser.add_argument("--port", type=int, help="端口号")
    parser.add_argument("--no-reload", action="store_true", help="禁用自动重载")
    
    args = parser.parse_args()
    
    # 显示环境信息
    print("=" * 50)
    print(f"AI儿童绘画动画后端服务")
    print(f"环境: {args.env}")
    print(f"主机: {args.host}")
    print(f"端口: {args.port or '默认'}")
    print(f"自动重载: {'禁用' if args.no_reload else '启用'}")
    print("=" * 50)
    
    # 启动应用
    start_app(
        env=args.env,
        host=args.host,
        port=args.port,
        reload=not args.no_reload
    )

if __name__ == "__main__":
    main()