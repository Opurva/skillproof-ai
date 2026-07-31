"""Tests for the protected user-profile feature."""

import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_current_user
from app.api.v1.endpoints.users import get_profile_service
from app.exceptions.profile import UsernameAlreadyExistsError
from app.main import app
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserProfileUpdate
from app.services.profile import ProfileService


def _build_user(**overrides: object) -> User:
    defaults: dict[str, object] = {
        "id": uuid.uuid4(),
        "email": "jane@example.com",
        "username": "jane_user",
        "full_name": "Jane Doe",
        "hashed_password": "$argon2id$fake$hash",
        "bio": None,
        "location": None,
        "linkedin_url": None,
        "website_url": None,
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


# ---------------------------------------------------------------------------
# Service tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_update_profile_updates_allowed_fields() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user()
    repository.get_by_username.return_value = None
    repository.update.side_effect = lambda value: value

    service = ProfileService(
        session=session,
        repository=repository,
    )

    payload = UserProfileUpdate(
        username="updated_user",
        full_name="Updated Name",
        bio="Data analyst and developer",
        location="Delhi",
        github_username="updated-user",
    )

    result = await service.update_profile(
        user,
        payload,
    )

    assert result.username == "updated_user"
    assert result.full_name == "Updated Name"
    assert result.bio == "Data analyst and developer"
    assert result.location == "Delhi"
    assert result.github_username == "updated-user"

    repository.update.assert_awaited_once_with(user)
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_profile_normalizes_username() -> None:
    payload = UserProfileUpdate(
        username="  Updated_User  ",
    )

    assert payload.username == "updated_user"


@pytest.mark.asyncio
async def test_update_profile_allows_existing_own_username() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user(username="jane_user")
    repository.get_by_username.return_value = user
    repository.update.side_effect = lambda value: value

    service = ProfileService(
        session=session,
        repository=repository,
    )

    result = await service.update_profile(
        user,
        UserProfileUpdate(
            username="jane_user",
            bio="Updated bio",
        ),
    )

    assert result.username == "jane_user"
    assert result.bio == "Updated bio"
    session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_profile_rejects_duplicate_username() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    current_user = _build_user(
        username="jane_user",
    )
    other_user = _build_user(
        id=uuid.uuid4(),
        username="taken_user",
    )

    repository.get_by_username.return_value = other_user

    service = ProfileService(
        session=session,
        repository=repository,
    )

    with pytest.raises(UsernameAlreadyExistsError):
        await service.update_profile(
            current_user,
            UserProfileUpdate(
                username="taken_user",
            ),
        )

    repository.update.assert_not_awaited()
    session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_profile_rolls_back_on_integrity_error() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=UserRepository)

    user = _build_user()
    repository.get_by_username.return_value = None
    repository.update.side_effect = IntegrityError(
        "UPDATE",
        {},
        Exception("unique violation"),
    )

    service = ProfileService(
        session=session,
        repository=repository,
    )

    with pytest.raises(UsernameAlreadyExistsError):
        await service.update_profile(
            user,
            UserProfileUpdate(
                username="taken_user",
            ),
        )

    session.rollback.assert_awaited_once()
    session.commit.assert_not_awaited()


def test_profile_update_rejects_empty_payload() -> None:
    with pytest.raises(ValueError):
        UserProfileUpdate()


def test_profile_update_rejects_blank_full_name() -> None:
    with pytest.raises(ValueError):
        UserProfileUpdate(
            full_name="   ",
        )


def test_profile_update_rejects_invalid_username_characters() -> None:
    with pytest.raises(ValueError):
        UserProfileUpdate(
            username="invalid user!",
        )


def test_profile_update_rejects_invalid_github_username() -> None:
    with pytest.raises(ValueError):
        UserProfileUpdate(
            github_username="-invalid-",
        )


# ---------------------------------------------------------------------------
# Endpoint tests
# ---------------------------------------------------------------------------


class _FakeProfileService:
    def __init__(
        self,
        user: User,
        duplicate_username: bool = False,
    ) -> None:
        self._user = user
        self._duplicate_username = duplicate_username

    async def update_profile(
        self,
        user: User,
        payload: UserProfileUpdate,
    ) -> User:
        if self._duplicate_username:
            raise UsernameAlreadyExistsError(
                payload.username or "unknown"
            )

        updates = payload.model_dump(
            exclude_unset=True,
        )

        for field_name, value in updates.items():
            if value is not None:
                value = str(value)

            setattr(
                self._user,
                field_name,
                value,
            )

        return self._user


@pytest.fixture
def profile_endpoint_overrides():
    current_user = _build_user()

    app.dependency_overrides[get_current_user] = (
        lambda: current_user
    )

    def _apply(
        profile_service: _FakeProfileService,
    ) -> User:
        app.dependency_overrides[get_profile_service] = (
            lambda: profile_service
        )
        return current_user

    yield _apply

    app.dependency_overrides.pop(
        get_current_user,
        None,
    )
    app.dependency_overrides.pop(
        get_profile_service,
        None,
    )


@pytest.mark.asyncio
async def test_get_profile_returns_current_user(
    client: AsyncClient,
    profile_endpoint_overrides,
) -> None:
    current_user = profile_endpoint_overrides(
        _FakeProfileService(
            _build_user(),
        )
    )

    response = await client.get(
        "/api/v1/users/me",
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(current_user.id)
    assert body["email"] == current_user.email
    assert "hashed_password" not in body
    assert "password" not in body


@pytest.mark.asyncio
async def test_update_profile_returns_updated_user(
    client: AsyncClient,
    profile_endpoint_overrides,
) -> None:
    user = _build_user()

    profile_endpoint_overrides(
        _FakeProfileService(user),
    )

    response = await client.patch(
        "/api/v1/users/me",
        json={
            "full_name": "Updated Name",
            "bio": "Building SkillProof AI",
            "location": "Delhi",
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["full_name"] == "Updated Name"
    assert body["bio"] == "Building SkillProof AI"
    assert body["location"] == "Delhi"
    assert "hashed_password" not in body


@pytest.mark.asyncio
async def test_update_profile_duplicate_username_returns_409(
    client: AsyncClient,
    profile_endpoint_overrides,
) -> None:
    user = _build_user()

    profile_endpoint_overrides(
        _FakeProfileService(
            user,
            duplicate_username=True,
        )
    )

    response = await client.patch(
        "/api/v1/users/me",
        json={
            "username": "taken_user",
        },
    )

    assert response.status_code == 409

    body = response.json()

    assert body["error"]["code"] == "CONFLICT"
    assert (
        body["error"]["message"]
        == "This username is already in use."
    )


@pytest.mark.asyncio
async def test_update_profile_rejects_empty_payload(
    client: AsyncClient,
    profile_endpoint_overrides,
) -> None:
    profile_endpoint_overrides(
        _FakeProfileService(
            _build_user(),
        )
    )

    response = await client.patch(
        "/api/v1/users/me",
        json={},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_profile_rejects_invalid_url(
    client: AsyncClient,
    profile_endpoint_overrides,
) -> None:
    profile_endpoint_overrides(
        _FakeProfileService(
            _build_user(),
        )
    )

    response = await client.patch(
        "/api/v1/users/me",
        json={
            "website_url": "not-a-valid-url",
        },
    )

    assert response.status_code == 422