"""Database repository for resume intelligence."""

import uuid
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.resume import Resume


class ResumeRepository:
    """Persistence operations for resumes."""

    def __init__(
        self,
        session: AsyncSession,
    ) -> None:
        self._session = session

    async def create(
        self,
        resume: Resume,
    ) -> Resume:
        self._session.add(resume)

        await self._session.flush()
        await self._session.refresh(resume)

        return resume

    async def list_for_user(
        self,
        user_id: uuid.UUID,
    ) -> Sequence[Resume]:
        result = await self._session.execute(
            select(Resume)
            .where(
                Resume.user_id == user_id
            )
            .order_by(
                Resume.created_at.desc()
            )
        )

        return result.scalars().all()

    async def get_for_user(
        self,
        resume_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Resume | None:
        result = await self._session.execute(
            select(Resume).where(
                Resume.id == resume_id,
                Resume.user_id == user_id,
            )
        )

        return result.scalar_one_or_none()

    async def delete(
        self,
        resume: Resume,
    ) -> None:
        await self._session.delete(resume)
        await self._session.flush()