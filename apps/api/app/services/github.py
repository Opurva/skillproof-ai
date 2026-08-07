"""Business logic for connecting and synchronizing GitHub accounts."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.github import (
    GitHubAPIError,
    GitHubNotConnectedError,
)
from app.integrations.github_client import GitHubClient
from app.models.github import (
    GitHubConnection,
    GitHubRepository,
)
from app.models.user import User
from app.repositories.github import GitHubRepositoryStore


class GitHubService:
    """GitHub connection and public repository synchronization."""

    def __init__(
        self,
        session: AsyncSession,
        repository: GitHubRepositoryStore | None = None,
        client: GitHubClient | None = None,
    ) -> None:
        self._session = session
        self._repository = (
            repository
            if repository is not None
            else GitHubRepositoryStore(session)
        )
        self._client = (
            client
            if client is not None
            else GitHubClient()
        )

    async def connect(
        self,
        user: User,
        username: str,
    ) -> tuple[GitHubConnection, int]:
        profile = await self._client.get_user(username)
        repositories = await self._client.list_repositories(
            profile["login"]
        )

        connection = (
            await self._repository.get_connection_by_user_id(user.id)
        )

        if connection is None:
            connection = GitHubConnection(
                user_id=user.id,
                github_user_id=profile["id"],
                github_username=profile["login"],
                profile_url=profile["html_url"],
            )
            await self._repository.add_connection(connection)

        self._apply_profile(connection, profile)

        try:
            synced_count = await self._sync_repositories(
                connection,
                repositories,
            )
            await self._session.commit()
            await self._session.refresh(connection)
        except IntegrityError as exc:
            await self._session.rollback()
            raise GitHubAPIError(
                "This GitHub account is already connected."
            ) from exc

        return connection, synced_count

    async def get_status(
        self,
        user: User,
    ) -> GitHubConnection | None:
        return await self._repository.get_connection_by_user_id(
            user.id
        )

    async def sync(
        self,
        user: User,
    ) -> tuple[GitHubConnection, int]:
        connection = (
            await self._repository.get_connection_by_user_id(user.id)
        )

        if connection is None:
            raise GitHubNotConnectedError()

        profile = await self._client.get_user(
            connection.github_username
        )
        repositories = await self._client.list_repositories(
            profile["login"]
        )

        self._apply_profile(connection, profile)

        synced_count = await self._sync_repositories(
            connection,
            repositories,
        )

        await self._session.commit()
        await self._session.refresh(connection)

        return connection, synced_count

    async def list_repositories(
        self,
        user: User,
    ):
        connection = (
            await self._repository.get_connection_by_user_id(user.id)
        )

        if connection is None:
            raise GitHubNotConnectedError()

        return await self._repository.list_repositories(
            connection.id
        )

    async def disconnect(
        self,
        user: User,
    ) -> None:
        connection = (
            await self._repository.get_connection_by_user_id(user.id)
        )

        if connection is None:
            raise GitHubNotConnectedError()

        await self._repository.delete_connection(connection)
        await self._session.commit()

    def _apply_profile(
        self,
        connection: GitHubConnection,
        profile: dict[str, Any],
    ) -> None:
        connection.github_user_id = profile["id"]
        connection.github_username = profile["login"]
        connection.display_name = profile.get("name")
        connection.bio = profile.get("bio")
        connection.avatar_url = profile.get("avatar_url")
        connection.profile_url = profile["html_url"]
        connection.public_repos = profile.get(
            "public_repos",
            0,
        )
        connection.followers = profile.get("followers", 0)
        connection.following = profile.get("following", 0)
        connection.last_synced_at = datetime.now(timezone.utc)

    async def _sync_repositories(
        self,
        connection: GitHubConnection,
        repositories: list[dict[str, Any]],
    ) -> int:
        existing_map = await self._repository.get_repository_map(
            connection.id
        )
        retained_ids: set[int] = set()
        synced_at = datetime.now(timezone.utc)

        for data in repositories:
            github_repo_id = data["id"]
            retained_ids.add(github_repo_id)

            repository = existing_map.get(github_repo_id)

            if repository is None:
                repository = GitHubRepository(
                    connection_id=connection.id,
                    github_repo_id=github_repo_id,
                    name=data["name"],
                    full_name=data["full_name"],
                    html_url=data["html_url"],
                )
                self._repository.add_repository(repository)

            repository.name = data["name"]
            repository.full_name = data["full_name"]
            repository.description = data.get("description")
            repository.html_url = data["html_url"]
            repository.homepage = data.get("homepage") or None
            repository.primary_language = data.get("language")
            repository.stars_count = data.get(
                "stargazers_count",
                0,
            )
            repository.forks_count = data.get(
                "forks_count",
                0,
            )
            repository.watchers_count = data.get(
                "watchers_count",
                0,
            )
            repository.open_issues_count = data.get(
                "open_issues_count",
                0,
            )
            repository.is_fork = data.get("fork", False)
            repository.is_archived = data.get(
                "archived",
                False,
            )
            repository.topics = data.get("topics") or []
            repository.default_branch = data.get(
                "default_branch"
            )
            repository.github_created_at = self._parse_datetime(
                data.get("created_at")
            )
            repository.github_updated_at = self._parse_datetime(
                data.get("updated_at")
            )
            repository.pushed_at = self._parse_datetime(
                data.get("pushed_at")
            )
            repository.synced_at = synced_at

        await self._repository.delete_missing_repositories(
            connection.id,
            retained_ids,
        )
        await self._session.flush()

        return len(repositories)

    @staticmethod
    def _parse_datetime(
        value: str | None,
    ) -> datetime | None:
        if value is None:
            return None

        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )