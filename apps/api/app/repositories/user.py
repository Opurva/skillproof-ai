"""Repository for User persistence.

This layer performs database access only. Business rules, HTTP errors,
and transaction decisions remain in the service layer.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    """Data-access layer for the User model."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(
        self,
        email: str,
    ) -> User | None:
        """Return the user with this email, or None."""
        result = await self._session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_by_username(
        self,
        username: str,
    ) -> User | None:
        """Return the user with this username, or None."""
        result = await self._session.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def get_by_id(
        self,
        user_id: uuid.UUID,
    ) -> User | None:
        """Return the user with this UUID, or None."""
        result = await self._session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        user: User,
    ) -> User:
        """Persist and return a new user."""
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def update(
        self,
        user: User,
    ) -> User:
        """Flush profile changes and return the refreshed user."""
        await self._session.flush()
        await self._session.refresh(user)
        return user