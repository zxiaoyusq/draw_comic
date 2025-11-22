#!/usr/bin/env python3
"""检查指定手机号的最新SMS验证码"""

import asyncio
import asyncpg

async def check_sms_code(phone: str):
    """查询指定手机号的最新SMS验证码"""
    conn = await asyncpg.connect(
        host="localhost",
        port=5432,
        user="zxy",
        password="squall333",
        database="draw"
    )
    
    try:
        # 查询最新的SMS验证码
        row = await conn.fetchrow(
            "SELECT phone, code, is_used, expires_at, created_at "
            "FROM draw.sms_codes "
            "WHERE phone = $1 "
            "ORDER BY created_at DESC "
            "LIMIT 1",
            phone
        )
        
        if row:
            print(f"手机号: {row['phone']}")
            print(f"验证码: {row['code']}")
            print(f"过期时间: {row['expires_at']}")
            print(f"是否已使用: {row['is_used']}")
            print(f"创建时间: {row['created_at']}")
            return row['code']
        else:
            print(f"未找到手机号 {phone} 的验证码记录")
            return None
            
    finally:
        await conn.close()

if __name__ == "__main__":
    code = asyncio.run(check_sms_code("13800138000"))
    if code:
        print(f"\n最新验证码: {code}")
    else:
        print("\n未找到验证码")