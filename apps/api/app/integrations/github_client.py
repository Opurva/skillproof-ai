"""Async client for GitHub's public REST API."""

from typing import Any

import httpx

from app.core.config import get_settings
from app.exceptions.github import (
    GitHubAPIError,
    GitHubUserNotFoundError,
)

settings = get_settings()


class GitHubClient:
    """Fetch public GitHub profiles, repositories and repository evidence."""

    def __init__(
        self,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._external_client = client

    def _headers(
        self,
        *,
        raw: bool = False,
    ) -> dict[str, str]:
        headers = {
            "Accept": (
                "application/vnd.github.raw+json"
                if raw
                else "application/vnd.github+json"
            ),
            "X-GitHub-Api-Version": settings.github_api_version,
            "User-Agent": settings.app_name,
        }

        if settings.github_api_token:
            headers["Authorization"] = (
                f"Bearer {settings.github_api_token}"
            )

        return headers

    async def get_user(
        self,
        username: str,
    ) -> dict[str, Any]:
        response = await self._request(
            "GET",
            f"/users/{username}",
        )

        return response.json()

    async def list_repositories(
        self,
        username: str,
    ) -> list[dict[str, Any]]:
        repositories: list[dict[str, Any]] = []
        page = 1

        while True:
            response = await self._request(
                "GET",
                f"/users/{username}/repos",
                params={
                    "type": "owner",
                    "sort": "updated",
                    "direction": "desc",
                    "per_page": 100,
                    "page": page,
                },
            )

            page_items = response.json()

            if not isinstance(page_items, list):
                raise GitHubAPIError(
                    "GitHub returned an unexpected repository response."
                )

            repositories.extend(page_items)

            if len(page_items) < 100:
                break

            page += 1

        return repositories

    async def get_repository_languages(
        self,
        owner: str,
        repository: str,
    ) -> dict[str, int]:
        """Return language byte counts for a public repository."""

        response = await self._request(
            "GET",
            f"/repos/{owner}/{repository}/languages",
        )

        data = response.json()

        if not isinstance(data, dict):
            return {}

        return {
            str(language): int(byte_count)
            for language, byte_count in data.items()
            if isinstance(byte_count, int)
        }

    async def get_repository_readme(
        self,
        owner: str,
        repository: str,
    ) -> str:
        """Return raw README text.

        Missing README files are treated as empty evidence rather than
        failing the entire GitHub analysis.
        """

        try:
            response = await self._request(
                "GET",
                f"/repos/{owner}/{repository}/readme",
                headers=self._headers(raw=True),
                allow_not_found=True,
            )
        except GitHubAPIError:
            return ""

        if response is None:
            return ""

        return response.text[:50_000]

    async def _request(
        self,
        method: str,
        path: str,
        *,
        allow_not_found: bool = False,
        headers: dict[str, str] | None = None,
        **kwargs: Any,
    ) -> httpx.Response | None:

        request_headers = (
            headers
            if headers is not None
            else self._headers()
        )

        try:
            if self._external_client is not None:
                response = await self._external_client.request(
                    method,
                    path,
                    headers=request_headers,
                    **kwargs,
                )
            else:
                async with httpx.AsyncClient(
                    base_url=settings.github_api_base_url,
                    timeout=settings.github_request_timeout_seconds,
                ) as client:
                    response = await client.request(
                        method,
                        path,
                        headers=request_headers,
                        **kwargs,
                    )

        except httpx.TimeoutException as exc:
            raise GitHubAPIError(
                "GitHub API request timed out."
            ) from exc

        except httpx.HTTPError as exc:
            raise GitHubAPIError(
                "GitHub API could not be reached."
            ) from exc

        if response.status_code == 404:
            if allow_not_found:
                return None

            if path.startswith("/users/"):
                username = path.split("/")[2]
                raise GitHubUserNotFoundError(username)

            raise GitHubAPIError(
                "Requested GitHub resource was not found."
            )

        if response.status_code in {
            403,
            429,
        }:
            raise GitHubAPIError(
                "GitHub API rate limit or access restriction reached."
            )

        if response.status_code >= 400:
            raise GitHubAPIError(
                f"GitHub API returned status {response.status_code}."
            )

        return response