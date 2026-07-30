"""Tests for user registration (repository, service, and endpoint layers).

No database, Redis, Celery, or network access required. The repository
layer is tested against a mocked AsyncSession; the service layer against
a mocked UserRepository; the endpoint layer via FastAPI dependency
override of `get_auth_service` — none of these touch a real PostgreSQL
instance, keeping the suite deterministic without extra test
infrastructure.
"""

import uuid
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import AsyncClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_auth_service
from app.core.security import verify_password
from app.exceptions.auth import DuplicateEmailError
from app.main import app
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import RegisterRequest
from app.services.auth import AuthService

VALID_PAYLOAD = {
    "email": "jane@example.com",
    "password": "StrongPassword123!",
    "full_name": "Jane Doe",
}


def _build_register_request(**overrides: object) -> RegisterRequest:
    data: dict[str, object] = dict(VALID_PAYLOAD)
    data.update(overrides)
    return RegisterRequest(**data)


def _build_user(**overrides: object) -> User:
    """Construct a fully-populated User instance without touching a database.

    User's created_at/updated_at/is_active/etc. rely on server_default,
    which only applies on a real INSERT — so tests that need a
    "DB-returned" user must set every field explicitly.
    """
    defaults: dict[str, object] = dict(
        id=uuid.uuid4(),
        email="jane@example.com",
        username="jane_ab12cd34",
        full_name="Jane Doe",
        hashed_password="$argon2id$fake$hash",
        avatar_url=None,
        github_username=None,
        is_active=True,
        is_verified=False,
        role="user",
        plan="free",
        last_login=None,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    defaults.update(overrides)
    return User(**defaults)


# --- Repository layer (mocked AsyncSession) ---


@pytest.mark.asyncio
async def test_repository_get_by_email_returns_user_when_found() -> None:
    session = AsyncMock(spec=AsyncSession)
    fake_user = _build_user()
    result_mock = MagicMock()
    result_mock.scalar_one_or_none.return_value = fake_user
    session.execute.return_value = result_mock

    repository = UserRepository(session)
    result = await repository.get_by_email("jane@example.com")

    assert result is fake_user
    session.execute.assert_awaited_once()


@pytest.mark.asyncio
async def test_repository_get_by_email_returns_none_when_not_found() -> None:
    session = AsyncMock(spec=AsyncSession)
    result_mock = MagicMock()
    result_mock.scalar_one_or_none.return_value = None
    session.execute.return_value = result_mock

    repository = UserRepository(session)
    result = await repository.get_by_email("missing@example.com")

    assert result is None


@pytest.mark.asyncio
async def test_repository_create_adds_flushes_and_refreshes() -> None:
    session = AsyncMock(spec=AsyncSession)
    user = _build_user()

    repository = UserRepository(session)
    result = await repository.create(user)

    session.add.assert_called_once_with(user)
    session.flush.assert_awaited_once()
    session.refresh.assert_awaited_once_with(user)
    assert result is user


# --- Service layer (mocked UserRepository) ---


@pytest.mark.asyncio
async def test_register_hashes_password_before_persisting() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = None
    repository.create.side_effect = lambda user: user  # simulate repo returning the same object

    service = AuthService(session=session, repository=repository)
    payload = _build_register_request(password="StrongPassword123!")

    created_user = await service.register(payload)

    persisted_user = repository.create.call_args.args[0]
    assert persisted_user.hashed_password != "StrongPassword123!"
    assert verify_password("StrongPassword123!", persisted_user.hashed_password) is True
    assert created_user.hashed_password != "StrongPassword123!"
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_register_raises_duplicate_when_email_already_exists() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = _build_user()

    service = AuthService(session=session, repository=repository)
    payload = _build_register_request()

    with pytest.raises(DuplicateEmailError):
        await service.register(payload)

    repository.create.assert_not_called()
    session.commit.assert_not_called()


@pytest.mark.asyncio
async def test_register_normalizes_email_before_lookup_and_persistence() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = None
    repository.create.side_effect = lambda user: user

    service = AuthService(session=session, repository=repository)
    # A plain namespace (not RegisterRequest) isolates AuthService's own
    # normalization logic from Pydantic/email-validator's independent
    # normalization behavior — this test targets `.strip().lower()` in
    # AuthService.register specifically.
    payload = SimpleNamespace(
        email="  User@EXAMPLE.com  ",
        password="StrongPassword123!",
        full_name="Jane Doe",
    )

    await service.register(payload)  # type: ignore[arg-type]

    looked_up_email = repository.get_by_email.call_args.args[0]
    persisted_user = repository.create.call_args.args[0]
    assert looked_up_email == "user@example.com"
    assert persisted_user.email == "user@example.com"


@pytest.mark.asyncio
async def test_register_converts_integrity_error_to_duplicate_email_and_rolls_back() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = None
    repository.create.side_effect = IntegrityError("INSERT", {}, Exception("unique violation"))

    service = AuthService(session=session, repository=repository)
    payload = _build_register_request()

    with pytest.raises(DuplicateEmailError):
        await service.register(payload)

    session.rollback.assert_awaited_once()
    session.commit.assert_not_called()


# --- Endpoint layer (dependency override, no real DB) ---


class _FakeAuthService:
    """Stand-in for AuthService used only to test the router in isolation."""

    def __init__(self, user: User | None = None, duplicate: bool = False) -> None:
        self._user = user
        self._duplicate = duplicate

    async def register(self, payload: RegisterRequest) -> User:
        if self._duplicate:
            raise DuplicateEmailError(payload.email)
        assert self._user is not None  # test misconfiguration guard, not a runtime path
        return self._user


@pytest.fixture
def override_auth_service():
    def _apply(fake_service: _FakeAuthService) -> None:
        app.dependency_overrides[get_auth_service] = lambda: fake_service

    yield _apply
    app.dependency_overrides.pop(get_auth_service, None)


@pytest.mark.asyncio
async def test_register_endpoint_returns_201_with_public_user_data(
    client: AsyncClient, override_auth_service
) -> None:
    fake_user = _build_user()
    override_auth_service(_FakeAuthService(user=fake_user))

    response = await client.post("/api/v1/auth/register", json=VALID_PAYLOAD)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "jane@example.com"
    assert "password" not in body
    assert "hashed_password" not in body


@pytest.mark.asyncio
async def test_register_endpoint_duplicate_email_returns_409(
    client: AsyncClient, override_auth_service
) -> None:
    override_auth_service(_FakeAuthService(duplicate=True))

    response = await client.post("/api/v1/auth/register", json=VALID_PAYLOAD)

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_endpoint_rejects_invalid_email(client: AsyncClient) -> None:
    payload = {**VALID_PAYLOAD, "email": "not-an-email"}
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_endpoint_rejects_short_password(client: AsyncClient) -> None:
    payload = {**VALID_PAYLOAD, "password": "short1!"}
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_endpoint_rejects_password_longer_than_128(client: AsyncClient) -> None:
    payload = {**VALID_PAYLOAD, "password": "a" * 129}
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_endpoint_rejects_blank_full_name(client: AsyncClient) -> None:
    payload = {**VALID_PAYLOAD, "full_name": "   "}
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 422

