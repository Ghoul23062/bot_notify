"""Database setup and session management with resilient SQLite WAL fallback and idle pool release."""

import logging
from typing import AsyncGenerator, Callable, Optional
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.config import settings

logger = logging.getLogger(__name__)

FALLBACK_SQLITE_URL = "sqlite+aiosqlite:///./bot_notify_fallback.db"
using_fallback_db: bool = False
fallback_reason: Optional[str] = None
_scheduler_wake_callback: Optional[Callable[[], None]] = None


def set_scheduler_wake_callback(cb: Optional[Callable[[], None]]) -> None:
    """Register callback invoked whenever reminder schedule changes in DB."""
    global _scheduler_wake_callback
    _scheduler_wake_callback = cb


def notify_scheduler_changed() -> None:
    """Wake the event-driven scheduler so it recomputes the next sleep interval."""
    cb = _scheduler_wake_callback
    if cb is not None:
        try:
            cb()
        except Exception:
            pass


def _build_engine(url: str) -> AsyncEngine:
    """Build SQLAlchemy async engine with dialect-appropriate pooling/PRAGMAs."""
    clean_url = url
    if "asyncpg" in clean_url:
        clean_url = clean_url.replace("?sslmode=require", "?ssl=require").replace("&sslmode=require", "&ssl=require")

    if "sqlite" not in clean_url:
        return create_async_engine(
            clean_url,
            echo=False,
            future=True,
            pool_pre_ping=True,
            pool_size=2,
            max_overflow=3,
            pool_recycle=240,
            connect_args={"timeout": 10},
        )

    eng = create_async_engine(
        clean_url,
        echo=False,
        future=True,
        pool_pre_ping=False,
    )
    if ":memory:" not in clean_url:
        @event.listens_for(eng.sync_engine, "connect")
        def _set_sqlite_pragmas(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA synchronous=NORMAL;")
            cursor.execute("PRAGMA temp_store=MEMORY;")
            cursor.close()
    return eng


# Create primary async engine
engine: AsyncEngine = _build_engine(settings.database_url)

# Async session factory (configured in-place on fallback so all imported references stay valid)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

Base = declarative_base()


async def release_idle_connections() -> None:
    """Dispose pooled Postgres connections so serverless DBs (e.g. Neon) can auto-suspend."""
    if "sqlite" not in str(engine.url):
        try:
            await engine.dispose()
        except Exception:
            pass


async def init_db(fallback_url: str = FALLBACK_SQLITE_URL) -> None:
    """Initialize database tables, falling back to local SQLite WAL if primary DB is unavailable."""
    global engine, using_fallback_db, fallback_reason
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        return
    except Exception as exc:
        if "sqlite" in str(engine.url):
            raise
        logger.error(
            f"Primary database unavailable ({exc}). Switching to local SQLite WAL fallback so bot & Mini App remain online."
        )
        try:
            await engine.dispose()
        except Exception:
            pass
        fb_engine = _build_engine(fallback_url)
        engine = fb_engine
        using_fallback_db = True
        fallback_reason = str(exc)
        AsyncSessionLocal.configure(bind=fb_engine)
        async with fb_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency / context manager generator for async DB session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
