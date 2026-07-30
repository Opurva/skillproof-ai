"""Tests for user login at the service and endpoint layers.

No database, Redis, Celery, or external network access is required.
The service layer uses a mocked UserRepository, while endpoint tests use
FastAPI dependency overrides for get_auth_service.
"""

import uuid
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_auth_service
from app.core.security import decode_access_token, hash_password
from app.exceptions.auth import InvalidCredentialsError
from app.main import app
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth import AuthService

VALID_LOGIN_PAYLOAD = {
    "email": "jane@example.com",
    "password": "StrongPassword123!",
}


def _build_login_request(**overrides: object) -> LoginRequest:
    data: dict[str, object] = dict(VALID_LOGIN_PAYLOAD)
    data.update(overrides)
    return LoginRequest(**data)


def _build_user(**overrides: object) -> User:
    """Construct a complete User instance without database access."""

    defaults: dict[str, object] = {
        "id": uuid.uuid4(),
        "email": "jane@example.com",
        "username": "jane_ab12cd34",
        "full_name": "Jane Doe",
        "hashed_password": hash_password("StrongPassword123!"),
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


# --- Service layer ---


@pytest.mark.asyncio
async def test_login_normalizes_email_before_repository_lookup() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = _build_user()

    service = AuthService(session=session, repository=repository)

    payload = SimpleNamespace(
        email="  Jane@EXAMPLE.com  ",
        password="StrongPassword123!",
    )

    await service.login(payload)  # type: ignore[arg-type]

    repository.get_by_email.assert_awaited_once_with("jane@example.com")


@pytest.mark.asyncio
async def test_login_with_correct_password_returns_token_response() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = _build_user()

    service = AuthService(session=session, repository=repository)

    result = await service.login(_build_login_request())

    assert isinstance(result, TokenResponse)
    assert result.access_token
    assert result.token_type == "bearer"
    assert result.expires_in > 0


@pytest.mark.asyncio
async def test_login_token_subject_matches_user_id() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user()
    repository.get_by_email.return_value = user

    service = AuthService(session=session, repository=repository)

    result = await service.login(_build_login_request())
    decoded_token = decode_access_token(result.access_token)

    assert decoded_token is not None
    assert decoded_token.sub == str(user.id)
    assert decoded_token.type == "access"


@pytest.mark.asyncio
async def test_login_unknown_email_raises_invalid_credentials() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = None

    service = AuthService(session=session, repository=repository)

    with pytest.raises(InvalidCredentialsError) as exc_info:
        await service.login(_build_login_request())

    assert str(exc_info.value) == "Invalid email or password"


@pytest.mark.asyncio
async def test_login_wrong_password_raises_invalid_credentials() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = _build_user()

    service = AuthService(session=session, repository=repository)

    with pytest.raises(InvalidCredentialsError) as exc_info:
        await service.login(
            _build_login_request(password="DefinitelyWrongPassword!")
        )

    assert str(exc_info.value) == "Invalid email or password"


@pytest.mark.asyncio
async def test_unknown_email_and_wrong_password_use_same_error_message() -> None:
    session = AsyncMock(spec=AsyncSession)

    missing_repository = AsyncMock(spec=UserRepository)
    missing_repository.get_by_email.return_value = None

    missing_service = AuthService(
        session=session,
        repository=missing_repository,
    )

    with pytest.raises(InvalidCredentialsError) as missing_error:
        await missing_service.login(_build_login_request())

    wrong_password_repository = AsyncMock(spec=UserRepository)
    wrong_password_repository.get_by_email.return_value = _build_user()

    wrong_password_service = AuthService(
        session=session,
        repository=wrong_password_repository,
    )

    with pytest.raises(InvalidCredentialsError) as password_error:
        await wrong_password_service.login(
            _build_login_request(password="WrongPassword123!")
        )

    assert str(missing_error.value) == str(password_error.value)
    assert str(missing_error.value) == "Invalid email or password"


@pytest.mark.asyncio
async def test_login_rejects_inactive_user() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = _build_user(is_active=False)

    service = AuthService(session=session, repository=repository)

    with pytest.raises(InvalidCredentialsError) as exc_info:
        await service.login(_build_login_request())

    assert str(exc_info.value) == "Invalid email or password"


@pytest.mark.asyncio
async def test_login_response_does_not_expose_password_hash() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user()
    repository.get_by_email.return_value = user

    service = AuthService(session=session, repository=repository)

    result = await service.login(_build_login_request())
    response_data = result.model_dump()

    assert "password" not in response_data
    assert "hashed_password" not in response_data
    assert user.hashed_password not in response_data.values()


# --- Endpoint layer ---


class _FakeLoginAuthService:
    """Stand-in for AuthService used to test the login router."""

    def __init__(
        self,
        token_response: TokenResponse | None = None,
        invalid_credentials: bool = False,
    ) -> None:
        self._token_response = token_response
        self._invalid_credentials = invalid_credentials

    async def login(self, payload: LoginRequest) -> TokenResponse:
        if self._invalid_credentials:
            raise InvalidCredentialsError()

        assert self._token_response is not None
        return self._token_response


@pytest.fixture
def override_login_auth_service():
    def _apply(fake_service: _FakeLoginAuthService) -> None:
        app.dependency_overrides[get_auth_service] = lambda: fake_service

    yield _apply

    app.dependency_overrides.pop(get_auth_service, None)


@pytest.mark.asyncio
async def test_login_endpoint_returns_200_with_access_token(
    client: AsyncClient,
    override_login_auth_service,
) -> None:
    token_response = TokenResponse(
        access_token="test-access-token",
        token_type="bearer",
        expires_in=1800,
    )

    override_login_auth_service(
        _FakeLoginAuthService(token_response=token_response)
    )

    response = await client.post(
        "/api/v1/auth/login",
        json=VALID_LOGIN_PAYLOAD,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["access_token"] == "test-access-token"
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 1800


@pytest.mark.asyncio
async def test_login_endpoint_invalid_email_returns_401(
    client: AsyncClient,
    override_login_auth_service,
) -> None:
    override_login_auth_service(
        _FakeLoginAuthService(invalid_credentials=True)
    )

    response = await client.post(
        "/api/v1/auth/login",
        json=VALID_LOGIN_PAYLOAD,
    )

    assert response.status_code == 401
    body = response.json()

    assert body["error"]["code"] == "UNAUTHORIZED"
    assert body["error"]["message"] == "Invalid email or password"
    assert body["error"]["details"] is None
    assert "request_id" in body
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.asyncio
async def test_login_endpoint_wrong_password_returns_same_401_response(
    client: AsyncClient,
    override_login_auth_service,
) -> None:
    override_login_auth_service(
        _FakeLoginAuthService(invalid_credentials=True)
    )

    response = await client.post(
        "/api/v1/auth/login",
        json={
            **VALID_LOGIN_PAYLOAD,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    body = response.json()

    assert body["error"]["code"] == "UNAUTHORIZED"
    assert body["error"]["message"] == "Invalid email or password"
    assert body["error"]["details"] is None
    assert "request_id" in body
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.asyncio
async def test_login_endpoint_rejects_invalid_email_format(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={
            **VALID_LOGIN_PAYLOAD,
            "email": "not-an-email",
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_endpoint_rejects_blank_password(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={
            **VALID_LOGIN_PAYLOAD,
            "password": "",
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_endpoint_rejects_password_longer_than_128(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/v1/auth/login",
        json={
            **VALID_LOGIN_PAYLOAD,
            "password": "a" * 129,
        },
    )

    assert response.status_code == 422