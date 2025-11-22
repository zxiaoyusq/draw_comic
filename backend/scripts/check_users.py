import asyncio
from sqlalchemy import text
from app.core.database import AsyncSessionLocal
from app.core.config import settings


async def main():
    schema = settings.DB_SCHEMA or "public"
    async with AsyncSessionLocal() as session:
        # 1) users表是否存在数据
        res = await session.execute(text(f"SELECT COUNT(*) FROM {schema}.users"))
        count = res.scalar() or 0
        print(f"users_count={count}")

        # 3) 检查users表的字段结构
        cols = await session.execute(
            text(
                """
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = :schema AND table_name = 'users'
                ORDER BY ordinal_position
                """
            ),
            {"schema": schema},
        )
        for row in cols.fetchall():
            print(f"col={row.column_name},{row.data_type},{row.is_nullable}")

        # 2) 如果没有数据，创建一个默认用户
        if count == 0:
            ins = await session.execute(
                text(
                    f"""
                    INSERT INTO {schema}.users (
                        phone, nickname
                    ) VALUES (
                        :phone, :nickname
                    ) RETURNING id
                    """
                ),
                {
                    "phone": "00000000000",
                    "nickname": "默认用户",
                },
            )
            new_id = ins.scalar()
            await session.commit()
            print(f"inserted_user_id={new_id}")


if __name__ == "__main__":
    asyncio.run(main())