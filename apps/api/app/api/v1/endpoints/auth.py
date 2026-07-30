"""Authentication HTTP endpoints.

Provides:

- POST /api/v1/auth/register
- POST /api/v1/auth/login

The router handles HTTP-specific concerns only. Authentication business
logic remains in AuthService.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.exceptions.auth import DuplicateEmailError, InvalidCredentialsError
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(
    session: AsyncSession = Depends(get_db),
) -> AuthService:
    """Construct an AuthService bound to the request database session.

    Keeping this as a module-level dependency allows tests to replace it
    through FastAPI's dependency_overrides mechanism.
    """
    return AuthService(session)


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Creates a new user account and returns public user data only.",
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


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Log in",
    description=(
        "Authenticates a user using email and password and returns "
        "a signed JWT access token."
    ),
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Invalid email or password",
            "headers": {
                "WWW-Authenticate": {
                    "description": "Authentication scheme required",
                    "schema": {
                        "type": "string",
                        "example": "Bearer",
                    },
                }
            },
        }
    },
)
async def login(
    payload: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    try:
        return await auth_service.login(payload)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc