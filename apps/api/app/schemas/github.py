"""Schemas for GitHub connection and repository synchronization."""

import uuid
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class GitHubConnectRequest(BaseModel):
    """Input for connecting a public GitHub profile."""

    username: str = Field(
        min_length=1,
        max_length=100,
    )

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(cls, value: object) -> object:
        if not isinstance(value, str):
            return value

        normalized = value.strip()

        if not normalized:
            raise ValueError("username must not be blank")

        if normalized.startswith("@"):
            normalized = normalized[1:]

        if not normalized:
            raise ValueError("username must not be blank")

        return normalized


class GitHubConnectionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    github_user_id: int
    github_username: str
    display_name: str | None
    bio: str | None
    avatar_url: str | None
    profile_url: str
    public_repos: int
    followers: int
    following: int
    last_synced_at: datetime | None
    created_at: datetime
    updated_at: datetime


class GitHubConnectionStatus(BaseModel):
    connected: bool
    connection: GitHubConnectionRead | None = None


class GitHubRepositoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    github_repo_id: int
    name: str
    full_name: str
    description: str | None
    html_url: str
    homepage: str | None
    primary_language: str | None
    stars_count: int
    forks_count: int
    watchers_count: int
    open_issues_count: int
    is_fork: bool
    is_archived: bool
    topics: list[str]
    default_branch: str | None
    github_created_at: datetime | None
    github_updated_at: datetime | None
    pushed_at: datetime | None
    synced_at: datetime


class GitHubSyncResponse(BaseModel):
    connection: GitHubConnectionRead
    repositories_synced: int