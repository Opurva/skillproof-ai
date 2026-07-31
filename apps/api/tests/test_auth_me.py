"""Tests for current-user authentication.

No database, Redis, Celery, or external network access is required.
Service tests use a mocked UserRepository, while endpoint tests use
FastAPI dependency overrides.
"""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import jwt
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_auth_service
from app.core.config import get_settings
from app.core.security import create_access_token, hash_password
from app.exceptions.auth import InvalidCredentialsError
from app.main import app
from app.models.user import User
from app.repositories.user import UserRepository
from app.services.auth import AuthService

settings = get_settings()


def _build_user(**overrides: object) -> User:
    """Construct a complete User instance without database access."""
    defaults: dict[str, object] = {
        "id": uuid.uuid4(),
        "email": "jane@example.com",
        "username": "jane_ab12cd34",
        "full_name": "Jane Doe",
        "hashed_password": hash_password(
            "StrongPassword123!"
        ),
        "avatar_url": None,
        "github_username": None,
        "is_active": True,
        "is_verified": False,
        "role": "user",
        "plan": "free",
        "last_login": None,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }

    defaults.update(overrides)
    return User(**defaults)


def _build_custom_token(
    *,
    subject: str,
    token_type: str = "access",
    expires_delta: timedelta = timedelta(minutes=30),
) -> str:
    """Build a JWT with custom claims for negative test cases."""
    now = datetime.now(timezone.utc)

    payload = {
        "sub": subject,
        "iat": now,
        "exp": now + expires_delta,
        "type": token_type,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


# ---------------------------------------------------------------------------
# Service layer
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_current_user_returns_matching_active_user() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user()
    repository.get_by_id.return_value = user

    service = AuthService(
        session=session,
        repository=repository,
    )

    token = create_access_token(subject=str(user.id))

    result = await service.get_current_user(token)

    assert result is user
    repository.get_by_id.assert_awaited_once_with(user.id)


@pytest.mark.asyncio
async def test_get_current_user_converts_subject_to_uuid() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user()
    repository.get_by_id.return_value = user

    service = AuthService(
        session=session,
        repository=repository,
    )

    token = create_access_token(subject=str(user.id))

    await service.get_current_user(token)

    requested_id = repository.get_by_id.await_args.args[0]

    assert isinstance(requested_id, uuid.UUID)
    assert requested_id == user.id


@pytest.mark.asyncio
async def test_get_current_user_rejects_malformed_token() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    service = AuthService(
        session=session,
        repository=repository,
    )

    with pytest.raises(InvalidCredentialsError):
        await service.get_current_user(
            "this-is-not-a-valid-jwt"
        )

    repository.get_by_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_user_rejects_expired_token() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    service = AuthService(
        session=session,
        repository=repository,
    )

    token = create_access_token(
        subject=str(uuid.uuid4()),
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(InvalidCredentialsError):
        await service.get_current_user(token)

    repository.get_by_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_user_rejects_wrong_token_type() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    service = AuthService(
        session=session,
        repository=repository,
    )

    token = _build_custom_token(
        subject=str(uuid.uuid4()),
        token_type="refresh",
    )

    with pytest.raises(InvalidCredentialsError):
        await service.get_current_user(token)

    repository.get_by_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_user_rejects_non_uuid_subject() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    service = AuthService(
        session=session,
        repository=repository,
    )

    token = create_access_token(
        subject="not-a-valid-user-uuid"
    )

    with pytest.raises(InvalidCredentialsError):
        await service.get_current_user(token)

    repository.get_by_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_user_rejects_missing_user() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_id.return_value = None

    service = AuthService(
        session=session,
        repository=repository,
    )

    user_id = uuid.uuid4()
    token = create_access_token(subject=str(user_id))

    with pytest.raises(InvalidCredentialsError):
        await service.get_current_user(token)

    repository.get_by_id.assert_awaited_once_with(user_id)


@pytest.mark.asyncio
async def test_get_current_user_rejects_inactive_user() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user(is_active=False)
    repository.get_by_id.return_value = user

    service = AuthService(
        session=session,
        repository=repository,
    )

    token = create_access_token(subject=str(user.id))

    with pytest.raises(InvalidCredentialsError):
        await service.get_current_user(token)


# ---------------------------------------------------------------------------
# Endpoint layer
# ---------------------------------------------------------------------------


class _FakeCurrentUserAuthService:
    """Stand-in for AuthService used by current-user endpoint tests."""

    def __init__(
        self,
        *,
        user: User | None = None,
        invalid_credentials: bool = False,
    ) -> None:
        self._user = user
        self._invalid_credentials = invalid_credentials
        self.received_token: str | None = None

    async def get_current_user(self, token: str) -> User:
        self.received_token = token

        if self._invalid_credentials:
            raise InvalidCredentialsError()

        assert self._user is not None
        return self._user


@pytest.fixture
def override_current_user_auth_service():
    """Override the endpoint's AuthService dependency."""
    applied_services: list[_FakeCurrentUserAuthService] = []

    def _apply(
        fake_service: _FakeCurrentUserAuthService,
    ) -> _FakeCurrentUserAuthService:
        app.dependency_overrides[get_auth_service] = (
            lambda: fake_service
        )
        applied_services.append(fake_service)
        return fake_service

    yield _apply

    app.dependency_overrides.pop(
        get_auth_service,
        None,
    )


@pytest.mark.asyncio
async def test_me_endpoint_returns_current_user(
    client: AsyncClient,
    override_current_user_auth_service,
) -> None:
    user = _build_user()

    fake_service = override_current_user_auth_service(
        _FakeCurrentUserAuthService(user=user)
    )

    response = await client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer test-access-token",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(user.id)
    assert body["email"] == user.email
    assert body["username"] == user.username
    assert body["full_name"] == user.full_name
    assert body["is_active"] is True
    assert fake_service.received_token == "test-access-token"


@pytest.mark.asyncio
async def test_me_endpoint_does_not_expose_password_hash(
    client: AsyncClient,
    override_current_user_auth_service,
) -> None:
    user = _build_user()

    override_current_user_auth_service(
        _FakeCurrentUserAuthService(user=user)
    )

    response = await client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer test-access-token",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert "password" not in body
    assert "hashed_password" not in body
    assert user.hashed_password not in body.values()


@pytest.mark.asyncio
async def test_me_endpoint_rejects_missing_authorization_header(
    client: AsyncClient,
    override_current_user_auth_service,
) -> None:
    fake_service = override_current_user_auth_service(
        _FakeCurrentUserAuthService(
            user=_build_user(),
        )
    )

    response = await client.get(
        "/api/v1/auth/me"
    )

    assert response.status_code == 401

    body = response.json()

    assert body["error"]["code"] == "UNAUTHORIZED"
    assert (
        body["error"]["message"]
        == "Could not validate credentials"
    )
    assert body["error"]["details"] is None
    assert "request_id" in body
    assert response.headers["www-authenticate"] == "Bearer"
    assert fake_service.received_token is None


@pytest.mark.asyncio
async def test_me_endpoint_rejects_invalid_access_token(
    client: AsyncClient,
    override_current_user_auth_service,
) -> None:
    fake_service = override_current_user_auth_service(
        _FakeCurrentUserAuthService(
            invalid_credentials=True,
        )
    )

    response = await client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid-token",
        },
    )

    assert response.status_code == 401

    body = response.json()

    assert body["error"]["code"] == "UNAUTHORIZED"
    assert (
        body["error"]["message"]
        == "Could not validate credentials"
    )
    assert body["error"]["details"] is None
    assert "request_id" in body
    assert response.headers["www-authenticate"] == "Bearer"
    assert fake_service.received_token == "invalid-token"


@pytest.mark.asyncio
async def test_me_endpoint_rejects_non_bearer_scheme(
    client: AsyncClient,
    override_current_user_auth_service,
) -> None:
    fake_service = override_current_user_auth_service(
        _FakeCurrentUserAuthService(
            user=_build_user(),
        )
    )

    response = await client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Basic abc123",
        },
    )

    assert response.status_code == 401

    body = response.json()

    assert body["error"]["code"] == "UNAUTHORIZED"
    assert response.headers["www-authenticate"] == "Bearer"
    assert fake_service.received_token is None