"""
Alembic environment script — async SQLAlchemy 2.x variant.

Follows the pattern from Alembic's own cookbook for async engines: a sync
`do_run_migrations` callback is invoked via `connection.run_sync(...)`
inside an async `run_migrations_online` coroutine.

The database URL is pulled from application settings (DATABASE_URL) rather
than hardcoded in alembic.ini, so a single source of truth (.env) governs
both the running app and migrations.

No model imports exist yet in Module 0 — `target_metadata` points at the
shared declarative Base, which currently has zero tables registered.
Later modules will import their model modules here (or in
app/models/__init__.py) so `alembic revision --autogenerate` can detect
schema changes.
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.core.config import get_settings
from app.db.base import Base
from app.models import GitHubConnection, GitHubRepository, Resume, User  # noqa: F401

# Alembic Config object, providing access to values in alembic.ini.
config = context.config

# Interpret the config file for logging (unless disabled).
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata used for 'autogenerate' support. Empty in Module 0 — populated
# as models are added in later modules.
target_metadata = Base.metadata

# Inject the live DATABASE_URL from application settings.
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.database_url)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (emits SQL without a live DB connection)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode using an async engine."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
