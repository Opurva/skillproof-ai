"""Resume upload and intelligence business logic."""

import uuid

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.resume import (
    ResumeNotFoundError,
    ResumeTooLargeError,
)
from app.models.resume import Resume
from app.models.user import User
from app.repositories.resume import ResumeRepository
from app.services.resume_analysis import analyze_resume
from app.services.resume_parser import extract_resume_text


MAX_RESUME_SIZE_BYTES = 5 * 1024 * 1024


class ResumeService:
    """Business logic for resume intelligence."""

    def __init__(
        self,
        session: AsyncSession,
        repository: ResumeRepository | None = None,
    ) -> None:
        self._session = session

        self._repository = (
            repository
            if repository is not None
            else ResumeRepository(session)
        )

    async def upload_and_analyze(
        self,
        user: User,
        upload: UploadFile,
    ) -> Resume:
        filename = upload.filename or "resume"

        file_bytes = await upload.read()

        if not file_bytes:
            raise ResumeTooLargeError(
                "Uploaded resume is empty."
            )

        if len(file_bytes) > MAX_RESUME_SIZE_BYTES:
            raise ResumeTooLargeError(
                "Resume must not exceed 5 MB."
            )

        extracted_text, file_type = extract_resume_text(
            file_bytes=file_bytes,
            filename=filename,
            content_type=upload.content_type,
        )

        analysis = analyze_resume(extracted_text)

        resume = Resume(
            user_id=user.id,
            filename=filename[:255],
            file_type=file_type,
            file_size_bytes=len(file_bytes),
            extracted_text=extracted_text,
            word_count=analysis["word_count"],
            ats_score=analysis["ats_score"],
            skills=analysis["skills"],
            section_scores=analysis["section_scores"],
            strengths=analysis["strengths"],
            weaknesses=analysis["weaknesses"],
            suggestions=analysis["suggestions"],
        )

        created_resume = await self._repository.create(
            resume
        )

        await self._session.commit()
        await self._session.refresh(created_resume)

        return created_resume

    async def list_resumes(
        self,
        user: User,
    ):
        return await self._repository.list_for_user(
            user.id
        )

    async def get_resume(
        self,
        user: User,
        resume_id: uuid.UUID,
    ) -> Resume:
        resume = await self._repository.get_for_user(
            resume_id,
            user.id,
        )

        if resume is None:
            raise ResumeNotFoundError()

        return resume

    async def delete_resume(
        self,
        user: User,
        resume_id: uuid.UUID,
    ) -> None:
        resume = await self._repository.get_for_user(
            resume_id,
            user.id,
        )

        if resume is None:
            raise ResumeNotFoundError()

        await self._repository.delete(resume)
        await self._session.commit()