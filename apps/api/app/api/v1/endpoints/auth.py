"""Authentication HTTP endpoints.

Provides:

- POST /api/v1/auth/register
- POST /api/v1/auth/login
- GET /api/v1/auth/me

The router handles HTTP-specific concerns only. Authentication business
logic remains in AuthService.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.exceptions.auth import (
    DuplicateEmailError,
    InvalidCredentialsError,
)
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.user import UserRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

bearer_scheme = HTTPBearer(
    auto_error=False,
    scheme_name="BearerAuth",
    description="Enter the JWT access token returned by the login endpoint.",
)


def get_auth_service(
    session: AsyncSession = Depends(get_db),
) -> AuthService:
    """Construct an AuthService for the current database session."""
    return AuthService(session)


def _unauthorized_exception() -> HTTPException:
    """Create the standard unauthorized HTTP response."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    auth_service: Annotated[
        AuthService,
        Depends(get_auth_service),
    ],
) -> User:
    """Resolve and authenticate the user from a Bearer access token."""
    if credentials is None:
        raise _unauthorized_exception()

    if credentials.scheme.lower() != "bearer":
        raise _unauthorized_exception()

    try:
        return await auth_service.get_current_user(
            credentials.credentials
        )
    except InvalidCredentialsError as exc:
        raise _unauthorized_exception() from exc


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


@router.get(
    "/me",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description=(
        "Returns the public profile of the user represented by the "
        "provided Bearer access token."
    ),
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Missing or invalid access token",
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
async def read_current_user(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
) -> UserRead:
    """Return the authenticated user's public profile."""
    return UserRead.model_validate(current_user)