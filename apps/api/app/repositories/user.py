"""Repository for User persistence.

Database-focused only — no business rules, no domain exceptions, no
HTTPException. SQLAlchemy errors (e.g. IntegrityError on a unique
constraint violation) are allowed to propagate to the caller; the
service layer (app/services/auth.py) decides whether to commit, roll
back, and how to translate the error into a domain exception.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    """Data-access layer for the User model."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_email(self, email: str) -> User | None:
        """Return the user with this email, or None if no such user exists."""
        result = await self._session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        """Persist a new user and return it with database-generated fields populated.

        Flushes (not commits) so a unique-constraint violation surfaces as
        an `IntegrityError` here without ending the transaction — the
        caller decides whether to commit or roll back.
        """
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user
