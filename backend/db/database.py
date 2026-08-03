from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import event
from sqlalchemy.orm import DeclarativeBase
from backend.config.settings import settings

connect_args = {}
if settings.USE_SQLITE:
    connect_args = {
        "check_same_thread": False,
        "timeout": 30,
    }

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    connect_args=connect_args
)

# 确保 SQLite 使用 UTF-8 编码和正确的 PRAGMA
if settings.USE_SQLITE:
    @event.listens_for(engine.sync_engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    if settings.USE_SQLITE:
        import sqlalchemy as sa
        migrations = [
            ("ALTER TABLE documents ADD COLUMN status VARCHAR(20) DEFAULT 'uploading'", "status"),
            ("ALTER TABLE documents ADD COLUMN error_message TEXT", "error_message"),
            ("ALTER TABLE query_logs ADD COLUMN user_id INTEGER", "user_id"),
            ("ALTER TABLE users ADD COLUMN avatar VARCHAR(500)", "avatar"),
        ]
        for sql, col_name in migrations:
            try:
                async with engine.begin() as conn:
                    await conn.execute(sa.text(sql))
            except Exception:
                pass

        eval_tables = ["rag_eval_runs", "rag_eval_questions"]
        try:
            async with engine.begin() as conn:
                for tbl in eval_tables:
                    await conn.execute(sa.text(f"DROP TABLE IF EXISTS {tbl}"))
                await conn.run_sync(Base.metadata.create_all)
        except Exception:
            pass