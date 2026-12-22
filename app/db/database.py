"""Database setup and session management with SQLAlchemy Async engine and SQLite WAL tuning."""

from typing import AsyncGenerator
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.config import settings

# Clean up database URL for asyncpg compatibility if sslmode parameter is present
db_url = settings.database_url
if "asyncpg" in db_url:
    db_url = db_url.replace("?sslmode=require", "?ssl=require").replace("&sslmode=require", "&ssl=require")

# Create async engine
engine = create_async_engine(
    db_url,
    echo=False,
    future=True,
    pool_pre_ping=("sqlite" not in db_url),
)

if "sqlite" in db_url and ":memory:" not in db_url:
    @event.listens_for(engine.sync_engine, "connect")
    def _set_sqlite_pragmas(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA synchronous=NORMAL;")
        cursor.execute("PRAGMA temp_store=MEMORY;")
        cursor.close()

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

Base = declarative_base()


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency / context manager generator for async DB session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
