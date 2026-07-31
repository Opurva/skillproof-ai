"""User-profile business logic."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.profile import UsernameAlreadyExistsError
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserProfileUpdate

_URL_FIELDS = {
    "linkedin_url",
    "website_url",
    "avatar_url",
}


class ProfileService:
    """Business logic for reading and updating user profiles."""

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

    async def update_profile(
        self,
        user: User,
        payload: UserProfileUpdate,
    ) -> User:
        """Apply validated profile changes to the current user.

        Raises:
            UsernameAlreadyExistsError: If another user already owns the
                requested username.
        """
        updates = payload.model_dump(
            exclude_unset=True,
        )

        requested_username = updates.get("username")

        if requested_username is not None:
            existing_user = await self._repository.get_by_username(
                requested_username
            )

            if (
                existing_user is not None
                and existing_user.id != user.id
            ):
                raise UsernameAlreadyExistsError(
                    requested_username
                )

        for field_name, value in updates.items():
            if (
                field_name in _URL_FIELDS
                and value is not None
            ):
                value = str(value)

            setattr(
                user,
                field_name,
                value,
            )

        try:
            updated_user = await self._repository.update(user)
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()

            if requested_username is not None:
                raise UsernameAlreadyExistsError(
                    requested_username
                ) from None

            raise

        return updated_user