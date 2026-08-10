"""Career readiness application service."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.resume import ResumeNotFoundError
from app.models.user import User
from app.repositories.resume import ResumeRepository
from app.schemas.career import CareerAnalysisResponse
from app.services.career import analyze_career_readiness


class CareerService:
    """Application service for target-role analysis."""

    def __init__(
        self,
        session: AsyncSession,
        resume_repository: ResumeRepository | None = None,
    ) -> None:
        self._resume_repository = (
            resume_repository
            if resume_repository is not None
            else ResumeRepository(session)
        )

    async def analyze(
        self,
        user: User,
        resume_id: uuid.UUID,
        target_role: str,
    ) -> CareerAnalysisResponse:

        resume = await self._resume_repository.get_for_user(
            resume_id,
            user.id,
        )

        if resume is None:
            raise ResumeNotFoundError()

        return analyze_career_readiness(
            resume,
            target_role,
        )