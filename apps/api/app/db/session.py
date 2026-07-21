"""
Async database engine and session management.

Exposes:
- `engine`: the process-wide async SQLAlchemy engine.
- `AsyncSessionLocal`: a session factory for use in scripts/tests.
- `get_db`: a FastAPI dependency that yields a request-scoped AsyncSession
  and guarantees it is closed after the request completes.
- `check_database_connectivity`: a lightweight `SELECT 1` used by the
  readiness endpoint. Never raises — callers get a bool.
"""

import logging
from typing import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

logger = logging.getLogger("skillproof.db")

settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding a request-scoped async session."""
    async with AsyncSessionLocal() as session:
        yield session


async def check_database_connectivity() -> bool:
    """Return True if a trivial query succeeds against PostgreSQL, else False.

    Used exclusively by the readiness endpoint. Deliberately swallows and
    logs the exception rather than propagating it, so a downed database
    produces a degraded readiness response instead of a 500.
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception as exc:  # noqa: BLE001 - intentional broad catch for a health probe
        logger.warning("Database connectivity check failed", extra={"error": str(exc)})
        return False
