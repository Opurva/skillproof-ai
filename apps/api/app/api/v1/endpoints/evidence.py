"""Skill evidence API endpoints."""

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_current_user
from app.db.session import get_db
from app.exceptions.github import GitHubNotConnectedError
from app.exceptions.resume import ResumeNotFoundError
from app.models.user import User
from app.schemas.evidence import (
    GitHubEvidenceRequest,
    GitHubEvidenceResponse,
)
from app.services.evidence_service import EvidenceService


router = APIRouter(
    prefix="/evidence",
    tags=["skill evidence"],
)


def get_evidence_service(
    session: AsyncSession = Depends(get_db),
) -> EvidenceService:
    return EvidenceService(session)


@router.post(
    "/github/analyze",
    response_model=GitHubEvidenceResponse,
    summary="Compare resume skills with GitHub project evidence",
)
async def analyze_github_skill_evidence(
    payload: GitHubEvidenceRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    evidence_service: Annotated[
        EvidenceService,
        Depends(get_evidence_service),
    ],
) -> GitHubEvidenceResponse:

    try:
        return await evidence_service.analyze_github(
            user=current_user,
            resume_id=payload.resume_id,
        )

    except ResumeNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume was not found.",
        ) from exc

    except GitHubNotConnectedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Connect and synchronize a GitHub account before "
                "running evidence analysis."
            ),
        ) from exc