# Database

## Module 0 scope

No application tables exist yet. This module only proves:

- The API can open an async connection to PostgreSQL and run `SELECT 1`
  (`app/db/session.py::check_database_connectivity`).
- Alembic is fully configured (`alembic.ini`, `alembic/env.py`) against
  the async engine, and `alembic upgrade head` runs cleanly against an
  **empty** migration chain — no fake/placeholder migrations were
  created (per engineering rule: don't create fake migrations merely to
  populate the versions folder).

## Connection configuration

`DATABASE_URL` uses the `postgresql+asyncpg://` scheme and is the single
source of truth for both the running application (`app/db/session.py`)
and Alembic (`alembic/env.py` reads it via `app.core.config.get_settings()`
rather than hardcoding a URL in `alembic.ini`).

## Adding the first real migration (Module 1+)

Once the first SQLAlchemy model is added under `app/models/`:

1. Import the model module in `app/models/__init__.py` so its table
   registers on `Base.metadata`.
2. Run `alembic revision --autogenerate -m "add <table> table"` from
   `apps/api/`.
3. **Inspect the generated migration file** — autogenerate is a starting
   point, not a guarantee; verify column types, nullability, and indexes
   before applying.
4. Run `alembic upgrade head`.

## Transactions

Multi-step database operations (introduced starting Module 1) must be
wrapped in a single transaction using the session's `async with
session.begin():` context, or explicit `commit()`/`rollback()` handling
in the repository layer — never partial commits across multiple service
calls.
