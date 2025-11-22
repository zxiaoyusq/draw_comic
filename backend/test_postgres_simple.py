#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PostgreSQL数据库连接测试脚本 - 简化版
"""

import asyncio
from sqlalchemy import text
from app.core.database import engine
from app.core.config import settings


async def test_postgres_connection():
    """测试PostgreSQL连接"""
    print("🚀 PostgreSQL数据库测试开始")
    print(f"🔗 数据库URL: {settings.DATABASE_URL}")
    print("=" * 50)
    
    try:
        # 测试基本连接
        async with engine.begin() as conn:
            # 检查数据库版本
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            print(f"✅ PostgreSQL版本: {version.split()[1]}")
            
            # 检查schema
            result = await conn.execute(text("SELECT schema_name FROM information_schema.schemata WHERE schema_name = 'draw'"))
            schema_exists = result.fetchone()
            if schema_exists:
                print("✅ draw schema 存在")
            else:
                print("⚠️  draw schema 不存在")
            
            # 检查表
            result = await conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'draw' 
                ORDER BY table_name
            """))
            tables = result.fetchall()
            if tables:
                print(f"📊 在draw schema中找到的表:")
                for table in tables:
                    print(f"   - {table[0]}")
            else:
                print("⚠️  在draw schema中没有找到表")
            
            # 测试插入和查询
            await conn.execute(text("CREATE TABLE IF NOT EXISTS draw.test_table (id SERIAL PRIMARY KEY, name VARCHAR(50))"))
            await conn.execute(text("INSERT INTO draw.test_table (name) VALUES ('测试数据')"))
            result = await conn.execute(text("SELECT * FROM draw.test_table"))
            test_data = result.fetchone()
            print(f"✅ 测试数据插入成功: ID={test_data[0]}, 名称={test_data[1]}")
            
            # 清理测试表
            await conn.execute(text("DROP TABLE draw.test_table"))
            print("✅ 测试表已清理")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    finally:
        await engine.dispose()
        print("\n🏁 测试完成")
    
    return True


if __name__ == "__main__":
    asyncio.run(test_postgres_connection())