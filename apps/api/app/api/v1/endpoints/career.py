"""Career readiness and skill-gap API."""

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
from app.exceptions.resume import ResumeNotFoundError
from app.models.user import User
from app.schemas.career import (
    CareerAnalysisRequest,
    CareerAnalysisResponse,
    CareerRoleRead,
)
from app.services.career import (
    CareerRoleNotFoundError,
    list_roles,
)
from app.services.career_service import CareerService


router = APIRouter(
    prefix="/career",
    tags=["career intelligence"],
)


def get_career_service(
    session: AsyncSession = Depends(get_db),
) -> CareerService:
    return CareerService(session)


@router.get(
    "/roles",
    response_model=list[CareerRoleRead],
    summary="List supported career roles",
)
async def get_roles() -> list[CareerRoleRead]:
    """Return roles supported by the readiness engine."""

    return list_roles()


@router.post(
    "/analyze",
    response_model=CareerAnalysisResponse,
    summary="Analyze target-role readiness",
    description=(
        "Compares resume skill evidence against a selected target role "
        "and generates an explainable readiness score and skill-gap plan."
    ),
)
async def analyze_role_readiness(
    payload: CareerAnalysisRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    career_service: Annotated[
        CareerService,
        Depends(get_career_service),
    ],
) -> CareerAnalysisResponse:

    try:
        return await career_service.analyze(
            user=current_user,
            resume_id=payload.resume_id,
            target_role=payload.target_role,
        )

    except ResumeNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume was not found.",
        ) from exc

    except CareerRoleNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc