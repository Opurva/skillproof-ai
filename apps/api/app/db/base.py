"""
SQLAlchemy declarative base.

All ORM models (added starting in later modules) inherit from `Base`.
Kept in its own module — separate from `session.py` — so Alembic's
`env.py` can import `Base.metadata` without also importing the engine
creation code (which requires a live DATABASE_URL at import time).
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""

    pass
