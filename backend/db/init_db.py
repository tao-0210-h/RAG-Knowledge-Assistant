import os
import sys
import asyncio

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.db.database import engine, Base
from backend.db.models import QueryLog, Document, AdminUser, HotTopic, SystemConfig
from backend.config.settings import settings


async def init_database():
    print("=" * 60)
    print("NovaTech 数据库初始化脚本")
    print("=" * 60)
    print()
    print(f"数据库连接: {settings.DATABASE_URL}")
    print()

    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        print("✅ 数据库表创建成功！")
        print()

        tables = Base.metadata.tables.keys()
        print("已创建的表：")
        for table in tables:
            print(f"  - {table}")

        print()
        print("✅ 数据库初始化完成！")

    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        print()
        print("请确保：")
        print("  1. MySQL 服务正在运行")
        print("  2. 数据库配置正确（在 .env 文件中）")
        print("  3. 数据库用户有创建表的权限")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(init_database())