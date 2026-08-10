"""Application service for enriched GitHub evidence analysis."""

import asyncio
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.github import GitHubNotConnectedError
from app.exceptions.resume import ResumeNotFoundError
from app.integrations.github_client import GitHubClient
from app.models.github import GitHubRepository
from app.models.user import User
from app.repositories.github import GitHubRepositoryStore
from app.repositories.resume import ResumeRepository
from app.schemas.evidence import GitHubEvidenceResponse
from app.services.evidence import (
    RepositoryEvidence,
    analyze_github_evidence,
)


class EvidenceService:
    """Combine resume claims with rich public GitHub evidence."""

    def __init__(
        self,
        session: AsyncSession,
        resume_repository: ResumeRepository | None = None,
        github_repository: GitHubRepositoryStore | None = None,
        github_client: GitHubClient | None = None,
    ) -> None:

        self._resume_repository = (
            resume_repository
            if resume_repository is not None
            else ResumeRepository(session)
        )

        self._github_repository = (
            github_repository
            if github_repository is not None
            else GitHubRepositoryStore(session)
        )

        self._github_client = (
            github_client
            if github_client is not None
            else GitHubClient()
        )

    async def analyze_github(
        self,
        user: User,
        resume_id: uuid.UUID,
    ) -> GitHubEvidenceResponse:

        resume = await self._resume_repository.get_for_user(
            resume_id,
            user.id,
        )

        if resume is None:
            raise ResumeNotFoundError()

        connection = (
            await self._github_repository.get_connection_by_user_id(
                user.id
            )
        )

        if connection is None:
            raise GitHubNotConnectedError()

        repositories = list(
            await self._github_repository.list_repositories(
                connection.id
            )
        )

        enriched_repositories = await asyncio.gather(
            *[
                self._enrich_repository(
                    connection.github_username,
                    repository,
                )
                for repository in repositories
            ]
        )

        return analyze_github_evidence(
            resume=resume,
            repositories=enriched_repositories,
            github_username=connection.github_username,
        )

    async def _enrich_repository(
        self,
        owner: str,
        repository: GitHubRepository,
    ) -> RepositoryEvidence:

        languages, readme = await asyncio.gather(
            self._github_client.get_repository_languages(
                owner,
                repository.name,
            ),
            self._github_client.get_repository_readme(
                owner,
                repository.name,
            ),
        )

        return RepositoryEvidence(
            repository=repository,
            languages=languages,
            readme=readme,
        )