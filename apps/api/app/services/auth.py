"""Authentication business logic.

This service owns authentication business rules and transaction
boundaries. Repositories remain database-focused, routers remain
HTTP-focused, and cryptographic primitives remain in core.security.
"""

import secrets
import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.exceptions.auth import DuplicateEmailError, InvalidCredentialsError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse

settings = get_settings()

# Used when a submitted email does not exist. Performing a real Argon2
# verification reduces the timing difference between:
# - an unknown email
# - a known email with an incorrect password
_DUMMY_PASSWORD_HASH = hash_password(
    "skillproof-dummy-password-not-for-login"
)


class AuthService:
    """Business logic for authentication use cases."""

    def __init__(
        self,
        session: AsyncSession,
        repository: UserRepository | None = None,
    ) -> None:
        self._session = session
        self._repository = (
            repository
            if repository is not None
            else UserRepository(session)
        )

    async def register(self, payload: RegisterRequest) -> User:
        """Register a new user.

        Raises:
            DuplicateEmailError: If the normalized email is already
                registered or a database uniqueness race occurs.
        """
        normalized_email = payload.email.strip().lower()

        existing_user = await self._repository.get_by_email(
            normalized_email
        )
        if existing_user is not None:
            raise DuplicateEmailError(normalized_email)

        user = User(
            email=normalized_email,
            username=self._generate_username(normalized_email),
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
        )

        try:
            created_user = await self._repository.create(user)
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            raise DuplicateEmailError(normalized_email) from None

        return created_user

    async def login(self, payload: LoginRequest) -> TokenResponse:
        """Authenticate a user and issue a JWT access token.

        Unknown emails, incorrect passwords, and inactive accounts all
        produce the same domain exception to avoid exposing account
        information.

        Raises:
            InvalidCredentialsError: When authentication fails.
        """
        normalized_email = payload.email.strip().lower()
        user = await self._repository.get_by_email(normalized_email)

        if user is None:
            verify_password(
                payload.password,
                _DUMMY_PASSWORD_HASH,
            )
            raise InvalidCredentialsError()

        password_is_valid = verify_password(
            payload.password,
            user.hashed_password,
        )

        if not password_is_valid:
            raise InvalidCredentialsError()

        if not user.is_active:
            raise InvalidCredentialsError()

        access_token = create_access_token(
            subject=str(user.id)
        )

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=(
                settings.access_token_expire_minutes * 60
            ),
        )

    async def get_current_user(self, token: str) -> User:
        """Return the active user represented by an access token.

        The method validates the JWT, parses its subject as a UUID,
        loads the corresponding user, and confirms that the account is
        active.

        All authentication failures collapse into the same exception so
        callers do not expose whether a token, user ID, or account state
        caused the failure.

        Raises:
            InvalidCredentialsError: If the token is invalid, expired,
                malformed, represents a missing user, or belongs to an
                inactive account.
        """
        token_payload = decode_access_token(token)

        if token_payload is None:
            raise InvalidCredentialsError()

        try:
            user_id = uuid.UUID(token_payload.sub)
        except (ValueError, TypeError, AttributeError):
            raise InvalidCredentialsError() from None

        user = await self._repository.get_by_id(user_id)

        if user is None:
            raise InvalidCredentialsError()

        if not user.is_active:
            raise InvalidCredentialsError()

        return user

    @staticmethod
    def _generate_username(email: str) -> str:
        """Derive a unique-looking username from the email local part."""
        local_part = email.split("@", 1)[0]

        sanitized = "".join(
            character
            for character in local_part
            if character.isalnum() or character == "_"
        ).lower()

        if len(sanitized) < 3:
            sanitized = f"user_{sanitized}"

        suffix = secrets.token_hex(4)

        return f"{sanitized[:40]}_{suffix}"[:50]