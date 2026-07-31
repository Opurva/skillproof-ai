"""Protected current-user profile endpoints."""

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
from app.exceptions.profile import UsernameAlreadyExistsError
from app.models.user import User
from app.schemas.user import (
    UserProfileUpdate,
    UserRead,
)
from app.services.profile import ProfileService

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


def get_profile_service(
    session: AsyncSession = Depends(get_db),
) -> ProfileService:
    """Create a request-scoped ProfileService."""
    return ProfileService(session)


@router.get(
    "/me",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
    description=(
        "Returns the authenticated user's public profile."
    ),
)
async def get_my_profile(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
) -> UserRead:
    """Return the authenticated user's profile."""
    return UserRead.model_validate(current_user)


@router.patch(
    "/me",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
    summary="Update current user profile",
    description=(
        "Updates selected public profile fields for the "
        "authenticated user."
    ),
    responses={
        status.HTTP_409_CONFLICT: {
            "description": "Username already exists",
        },
    },
)
async def update_my_profile(
    payload: UserProfileUpdate,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    profile_service: Annotated[
        ProfileService,
        Depends(get_profile_service),
    ],
) -> UserRead:
    """Update and return the authenticated user's profile."""
    try:
        updated_user = await profile_service.update_profile(
            current_user,
            payload,
        )
    except UsernameAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This username is already in use.",
        ) from exc

    return UserRead.model_validate(updated_user)