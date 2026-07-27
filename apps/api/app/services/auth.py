"""Authentication business logic: registration.

This service owns the transactional boundary for registration — the
repository only flushes (surfacing constraint violations early); this
service commits on success and rolls back on failure. It also owns
password hashing and email normalization, neither of which belong in the
repository (database-focused only) or the router (thin, HTTP-focused
only).
"""

import secrets

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.exceptions.auth import DuplicateEmailError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import RegisterRequest


class AuthService:
    """Business logic for authentication use cases (registration only, for now)."""

    def __init__(self, session: AsyncSession, repository: UserRepository | None = None) -> None:
        self._session = session
        # `repository` is injectable so unit tests can supply a fake/mock
        # without a real database session; production callers (see
        # get_auth_service in app/api/v1/endpoints/auth.py) only ever pass
        # `session` and let this default construct the real repository.
        self._repository = repository if repository is not None else UserRepository(session)

    async def register(self, payload: RegisterRequest) -> User:
        """Register a new user.

        Raises:
            DuplicateEmailError: if the (normalized) email is already
                registered — either detected by the pre-check, or by a
                unique-constraint violation during insert (race
                condition between the pre-check and the insert).
        """
        normalized_email = payload.email.strip().lower()

        existing_user = await self._repository.get_by_email(normalized_email)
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
            # Race condition: another request registered this email (or,
            # in principle, generated a colliding username — see
            # _generate_username) between our pre-check and this insert.
            # Roll back the failed transaction and report it the same way
            # as the pre-check case, without leaking the underlying
            # database error.
            await self._session.rollback()
            raise DuplicateEmailError(normalized_email) from None

        return created_user

    @staticmethod
    def _generate_username(email: str) -> str:
        """Derive a username from the email's local part.

        Module 1 - Part 3 scope note: registration only collects email,
        password, and full_name (see RegisterRequest) — there is no
        username input. The User model requires a unique username
        (Module 1 - Part 1), so one is generated here: the email's local
        part, sanitized, plus a short random suffix. The suffix makes
        collisions negligible without an extra uniqueness-check query
        (email uniqueness is already enforced by the pre-check above and
        the database constraint). Revisit this if a later module wants
        user-chosen or human-friendly usernames.
        """
        local_part = email.split("@", 1)[0]
        sanitized = "".join(ch for ch in local_part if ch.isalnum() or ch == "_").lower()
        if len(sanitized) < 3:
            sanitized = f"user_{sanitized}"
        suffix = secrets.token_hex(4)
        return f"{sanitized[:40]}_{suffix}"[:50]
