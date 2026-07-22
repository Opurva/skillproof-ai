"""
Model package init.

Every ORM model module must be imported here so it registers on
`Base.metadata` before Alembic's `env.py` (which imports `app.db.base.Base`)
runs autogenerate — otherwise `alembic revision --autogenerate` won't see
the table and will produce an empty migration.
"""

from app.models.user import User

__all__ = ["User"]
