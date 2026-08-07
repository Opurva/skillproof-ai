"""GitHub connection and synchronized repository ORM models."""

import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class GitHubConnection(Base):
    """A SkillProof user's connected public GitHub profile."""

    __tablename__ = "github_connections"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    github_user_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        unique=True,
        index=True,
    )
    github_username: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    display_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )
    bio: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    avatar_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )
    profile_url: Mapped[str] = mapped_column(
        String(2048),
        nullable=False,
    )

    public_repos: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    followers: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    following: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    last_synced_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class GitHubRepository(Base):
    """A public GitHub repository synchronized for a connection."""

    __tablename__ = "github_repositories"
    __table_args__ = (
        UniqueConstraint(
            "connection_id",
            "github_repo_id",
            name="uq_github_repository_connection_repo",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    connection_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey(
            "github_connections.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    github_repo_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    html_url: Mapped[str] = mapped_column(
        String(2048),
        nullable=False,
    )
    homepage: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )
    primary_language: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    stars_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    forks_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    watchers_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    open_issues_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    is_fork: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )
    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    topics: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )
    default_branch: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    github_created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    github_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    pushed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )