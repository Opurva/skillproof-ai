"""Protected Resume Intelligence API endpoints."""

import uuid
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_current_user
from app.db.session import get_db
from app.exceptions.resume import (
    ResumeExtractionError,
    ResumeNotFoundError,
    ResumeTooLargeError,
    ResumeUnsupportedFileError,
)
from app.models.user import User
from app.schemas.resume import (
    ResumeRead,
    ResumeSummary,
)
from app.services.resume import ResumeService


router = APIRouter(
    prefix="/resumes",
    tags=["resume intelligence"],
)


def get_resume_service(
    session: AsyncSession = Depends(get_db),
) -> ResumeService:
    return ResumeService(session)


@router.post(
    "/upload",
    response_model=ResumeRead,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and analyze resume",
)
async def upload_resume(
    file: Annotated[
        UploadFile,
        File(description="PDF or DOCX resume, maximum 5 MB"),
    ],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    resume_service: Annotated[
        ResumeService,
        Depends(get_resume_service),
    ],
) -> ResumeRead:
    try:
        resume = await resume_service.upload_and_analyze(
            current_user,
            file,
        )

    except ResumeUnsupportedFileError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only PDF and DOCX resumes are supported.",
        ) from exc

    except ResumeTooLargeError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=str(exc),
        ) from exc

    except ResumeExtractionError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return ResumeRead.model_validate(resume)


@router.get(
    "",
    response_model=list[ResumeSummary],
    summary="List current user's resumes",
)
async def list_resumes(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    resume_service: Annotated[
        ResumeService,
        Depends(get_resume_service),
    ],
) -> list[ResumeSummary]:
    resumes = await resume_service.list_resumes(
        current_user
    )

    return [
        ResumeSummary.model_validate(resume)
        for resume in resumes
    ]


@router.get(
    "/{resume_id}",
    response_model=ResumeRead,
    summary="Get resume analysis",
)
async def get_resume(
    resume_id: uuid.UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    resume_service: Annotated[
        ResumeService,
        Depends(get_resume_service),
    ],
) -> ResumeRead:
    try:
        resume = await resume_service.get_resume(
            current_user,
            resume_id,
        )

    except ResumeNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume was not found.",
        ) from exc

    return ResumeRead.model_validate(resume)


@router.delete(
    "/{resume_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete resume analysis",
)
async def delete_resume(
    resume_id: uuid.UUID,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    resume_service: Annotated[
        ResumeService,
        Depends(get_resume_service),
    ],
) -> Response:
    try:
        await resume_service.delete_resume(
            current_user,
            resume_id,
        )

    except ResumeNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume was not found.",
        ) from exc

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )