#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PostgreSQL数据库连接测试脚本
"""

import asyncio
import sys
from datetime import datetime
from sqlalchemy import text
from app.core.database import engine, get_db, check_db_connection
from app.models import User, Child, Drawing
from app.core.config import settings


async def test_postgres_connection():
    """测试PostgreSQL连接"""
    print("🔄 开始测试PostgreSQL连接...")
    
    # 测试基本连接
    db_ok = await check_db_connection()
    if db_ok:
        print("✅ 数据库连接成功")
    else:
        print("❌ 数据库连接失败")
        return False
    
    # 测试查询schema
    async with engine.begin() as conn:
        try:
            result = await conn.execute(text("SELECT current_schema()"))
            current_schema = result.scalar()
            print(f"📋 当前schema: {current_schema}")
            
            result = await conn.execute(text("SELECT schema_name FROM information_schema.schemata WHERE schema_name = 'draw'"))
            schema_exists = result.fetchone()
            if schema_exists:
                print("✅ draw schema 存在")
            else:
                print("⚠️  draw schema 不存在")
                
        except Exception as e:
            print(f"❌ Schema查询失败: {e}")
    
    return True


async def test_table_operations():
    """测试表操作"""
    print("\n🔄 开始测试表操作...")
    
    async with get_db() as db:
        try:
            # 检查表是否存在
            result = await db.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'draw' 
                AND table_name IN ('users', 'children', 'drawings')
            """))
            tables = result.fetchall()
            print(f"📊 找到的表: {[table[0] for table in tables]}")
            
            # 清空测试数据
            await db.execute(text("DELETE FROM draw.users WHERE phone = '+8613800138000'"))
            await db.commit()
            
            # 创建测试用户
            user = User(
                phone="+8613800138000",
                nickname="测试用户",
                avatar_url="https://example.com/avatar.jpg",
                is_active=True,
                is_premium=False
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            print(f"✅ 创建用户成功: ID={user.id}, 昵称={user.nickname}")
            
            # 创建测试儿童
            child = Child(
                user_id=user.id,
                name="小明",
                age=8,
                avatar_url="https://example.com/child_avatar.jpg"
            )
            db.add(child)
            await db.commit()
            await db.refresh(child)
            print(f"✅ 创建儿童成功: ID={child.id}, 名字={child.name}")
            
            # 创建测试绘画
            drawing = Drawing(
                user_id=user.id,
                child_id=child.id,
                title="我的小猫",
                description="一只可爱的小猫",
                image_url="https://example.com/drawing.jpg",
                image_width=1024,
                image_height=768,
                file_size=2048000,
                file_format="image/jpeg",
                status="pending"
            )
            db.add(drawing)
            await db.commit()
            await db.refresh(drawing)
            print(f"✅ 创建绘画成功: ID={drawing.id}, 标题={drawing.title}")
            
            # 查询测试数据
            result = await db.execute(text("""
                SELECT u.nickname, c.name, d.title, d.status
                FROM draw.users u
                JOIN draw.children c ON u.id = c.user_id
                JOIN draw.drawings d ON u.id = d.user_id
                WHERE u.phone = '+8613800138000'
            """))
            data = result.fetchone()
            if data:
                print(f"📋 查询结果: 用户={data[0]}, 儿童={data[1]}, 绘画={data[2]}, 状态={data[3]}")
            
            # 清理测试数据
            await db.execute(text("DELETE FROM draw.drawings WHERE user_id = :user_id"), {"user_id": user.id})
            await db.execute(text("DELETE FROM draw.children WHERE user_id = :user_id"), {"user_id": user.id})
            await db.execute(text("DELETE FROM draw.users WHERE id = :user_id"), {"user_id": user.id})
            await db.commit()
            print("✅ 清理测试数据完成")
            
        except Exception as e:
            print(f"❌ 表操作失败: {e}")
            await db.rollback()
            return False
    
    return True


async def main():
    """主函数"""
    print("🚀 PostgreSQL数据库测试开始")
    print(f"🔗 数据库URL: {settings.DATABASE_URL}")
    print(f"🗄️  Schema: draw")
    print("=" * 50)
    
    try:
        # 测试连接
        connection_ok = await test_postgres_connection()
        if not connection_ok:
            print("❌ 连接测试失败，退出")
            return
        
        # 测试表操作
        operations_ok = await test_table_operations()
        if not operations_ok:
            print("❌ 表操作测试失败")
        else:
            print("✅ 所有测试通过！")
            
    except Exception as e:
        print(f"❌ 测试过程出错: {e}")
    finally:
        # 关闭引擎
        await engine.dispose()
        print("\n🏁 测试完成")


if __name__ == "__main__":
    asyncio.run(main())