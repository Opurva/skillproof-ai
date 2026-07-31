"""Repository for User persistence.

Database-focused only — no business rules, no domain exceptions, no
HTTPException. SQLAlchemy errors are allowed to propagate to the caller.
The service layer decides transaction boundaries and translates errors
into domain exceptions.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    """Data-access layer for the User model."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(self, email: str) -> User | None:
        """Return the user with this email, or None if no user exists."""
        result = await self._session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        """Return the user with this UUID, or None if no user exists."""
        result = await self._session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        """Persist a new user and return the populated ORM object.

        The repository flushes but does not commit. Transaction ownership
        remains with the service layer.
        """
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user