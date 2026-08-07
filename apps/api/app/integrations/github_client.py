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
    """Fetch public GitHub profiles and repositories."""

    def __init__(
        self,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._external_client = client

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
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

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> httpx.Response:
        try:
            if self._external_client is not None:
                response = await self._external_client.request(
                    method,
                    path,
                    headers=self._headers(),
                    **kwargs,
                )
            else:
                async with httpx.AsyncClient(
                    base_url=settings.github_api_base_url,
                    timeout=settings.github_request_timeout_seconds,
                    headers=self._headers(),
                ) as client:
                    response = await client.request(
                        method,
                        path,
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
            username = path.split("/")[2]
            raise GitHubUserNotFoundError(username)

        if response.status_code == 403:
            raise GitHubAPIError(
                "GitHub API rate limit or access restriction reached."
            )

        if response.status_code >= 400:
            raise GitHubAPIError(
                f"GitHub API returned status {response.status_code}."
            )

        return response