"""POST /api/v1/auth/register.

Placed under app/api/v1/endpoints/, matching the existing health.py
convention, rather than directly under app/api/v1/ — kept consistent
with the project's established router-registration pattern (see
app/api/v1/router.py).
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.exceptions.auth import DuplicateEmailError
from app.schemas.auth import RegisterRequest
from app.schemas.user import UserRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(session: AsyncSession = Depends(get_db)) -> AuthService:
    """FastAPI dependency constructing an AuthService bound to the request's session.

    Exposed as a module-level dependency (rather than inlined) so tests
    can override it via `app.dependency_overrides[get_auth_service]`
    without needing a real database session.
    """
    return AuthService(session)


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Creates a new user account. Returns public user data only.",
)
async def register(
    payload: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserRead:
    try:
        user = await auth_service.register(payload)
    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        ) from exc

    return UserRead.model_validate(user)
