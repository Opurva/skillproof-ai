"""
User ORM model.

This is the database foundation for authentication (Module 1 - Part 1).
No authentication logic, hashing, or endpoints live here — this module
only defines the persisted shape of a user record. Password hashing,
JWT issuance, login/signup flows, and repository/service layers that
operate on this model are deliberately out of scope and arrive in
Module 1 - Part 2+.

Column choices:
- `id` is a server-generated UUID (v4) primary key rather than an
  auto-incrementing integer, so IDs are non-guessable and safe to expose
  in URLs/tokens once auth exists.
- `email` and `username` are both unique and indexed — either can be used
  as a login identifier later.
- `hashed_password` stores only the hash (never a plaintext password);
  the column exists here so the schema is complete, but nothing in this
  module writes or reads it — that's Module 1 - Part 2 (password hashing
  + signup/login).
- `role` and `plan` are plain strings with sane defaults rather than
  enums for now, since the full set of roles/plans isn't finalized yet;
  revisiting this as a proper enum type is a reasonable future migration
  once the product's role/plan model stabilizes.
- `created_at` / `updated_at` are timezone-aware (`DateTime(timezone=True)`)
  and default to the current UTC time at the database level
  (`server_default=func.now()`), so timestamps are consistent regardless
  of which application server or timezone inserts the row.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    """A registered SkillProof AI user."""

    __tablename__ = "users"

    # UUID is generated application-side (uuid.uuid4) rather than via a
    # PostgreSQL server_default like gen_random_uuid(), which would require
    # enabling the pgcrypto extension. This keeps the schema
    # extension-free; revisit if a future module needs DB-side generation
    # (e.g. bulk inserts bypassing the ORM).
    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)

    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    avatar_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    github_username: Mapped[str | None] = mapped_column(String(100), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")

    role: Mapped[str] = mapped_column(String(30), nullable=False, default="user", server_default="user")
    plan: Mapped[str] = mapped_column(String(30), nullable=False, default="free", server_default="free")

    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    def __repr__(self) -> str:
        # Deliberately omits hashed_password and email from repr to avoid
        # accidentally leaking sensitive data into logs/tracebacks.
        return f"<User id={self.id} username={self.username!r}>"
