"""Database repository for GitHub integration."""

import uuid
from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.github import (
    GitHubConnection,
    GitHubRepository,
)


class GitHubRepositoryStore:
    """Persistence operations for GitHub connections and repositories."""

    def __init__(
        self,
        session: AsyncSession,
    ) -> None:
        self._session = session

    async def get_connection_by_user_id(
        self,
        user_id: uuid.UUID,
    ) -> GitHubConnection | None:
        result = await self._session.execute(
            select(GitHubConnection).where(
                GitHubConnection.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def add_connection(
        self,
        connection: GitHubConnection,
    ) -> GitHubConnection:
        self._session.add(connection)
        await self._session.flush()
        return connection

    async def list_repositories(
        self,
        connection_id: uuid.UUID,
    ) -> Sequence[GitHubRepository]:
        result = await self._session.execute(
            select(GitHubRepository)
            .where(
                GitHubRepository.connection_id == connection_id
            )
            .order_by(
                GitHubRepository.stars_count.desc(),
                GitHubRepository.github_updated_at.desc(),
            )
        )
        return result.scalars().all()

    async def get_repository_map(
        self,
        connection_id: uuid.UUID,
    ) -> dict[int, GitHubRepository]:
        repositories = await self.list_repositories(connection_id)

        return {
            repository.github_repo_id: repository
            for repository in repositories
        }

    def add_repository(
        self,
        repository: GitHubRepository,
    ) -> None:
        self._session.add(repository)

    async def delete_missing_repositories(
        self,
        connection_id: uuid.UUID,
        retained_github_ids: set[int],
    ) -> None:
        statement = delete(GitHubRepository).where(
            GitHubRepository.connection_id == connection_id
        )

        if retained_github_ids:
            statement = statement.where(
                GitHubRepository.github_repo_id.not_in(
                    retained_github_ids
                )
            )

        await self._session.execute(statement)

    async def delete_connection(
        self,
        connection: GitHubConnection,
    ) -> None:
        await self._session.delete(connection)
        await self._session.flush()