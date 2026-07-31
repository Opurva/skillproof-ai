"""Pydantic schemas for user accounts and public profiles."""

import uuid
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
)


class UserBase(BaseModel):
    """Fields shared by user creation and public responses."""

    email: EmailStr
    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[A-Za-z0-9_]+$",
    )
    full_name: str = Field(
        min_length=1,
        max_length=150,
    )

    bio: str | None = Field(
        default=None,
        max_length=1000,
    )
    location: str | None = Field(
        default=None,
        max_length=150,
    )
    linkedin_url: str | None = Field(
        default=None,
        max_length=2048,
    )
    website_url: str | None = Field(
        default=None,
        max_length=2048,
    )
    avatar_url: str | None = Field(
        default=None,
        max_length=2048,
    )
    github_username: str | None = Field(
        default=None,
        max_length=39,
    )


class UserCreate(UserBase):
    """Input shape for creating a user."""

    password: str = Field(
        min_length=8,
        max_length=128,
    )


class UserRead(UserBase):
    """Public user representation.

    Password and password hash fields are deliberately excluded.
    """

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    is_verified: bool
    role: str
    plan: str
    last_login: datetime | None
    created_at: datetime
    updated_at: datetime


class UserProfileUpdate(BaseModel):
    """Partial update payload for PATCH /api/v1/users/me."""

    username: str | None = Field(
        default=None,
        min_length=3,
        max_length=50,
        pattern=r"^[A-Za-z0-9_]+$",
    )
    full_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
    )
    bio: str | None = Field(
        default=None,
        max_length=1000,
    )
    location: str | None = Field(
        default=None,
        max_length=150,
    )
    linkedin_url: HttpUrl | None = None
    website_url: HttpUrl | None = None
    avatar_url: HttpUrl | None = None
    github_username: str | None = Field(
        default=None,
        max_length=39,
    )

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            raise ValueError("username cannot be null")

        if not isinstance(value, str):
            return value

        normalized = value.strip().lower()

        if not normalized:
            raise ValueError("username must not be blank")

        return normalized

    @field_validator("full_name", mode="before")
    @classmethod
    def normalize_full_name(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            raise ValueError("full_name cannot be null")

        if not isinstance(value, str):
            return value

        normalized = value.strip()

        if not normalized:
            raise ValueError("full_name must not be blank")

        return normalized

    @field_validator("bio", "location", mode="before")
    @classmethod
    def normalize_optional_text(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        if not isinstance(value, str):
            return value

        normalized = value.strip()

        return normalized or None

    @field_validator("github_username", mode="before")
    @classmethod
    def normalize_and_validate_github_username(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        if not isinstance(value, str):
            return value

        normalized = value.strip()

        if not normalized:
            return None

        if len(normalized) > 39:
            raise ValueError(
                "github_username must contain at most 39 characters"
            )

        if not all(
            character.isalnum() or character == "-"
            for character in normalized
        ):
            raise ValueError(
                "github_username may only contain letters, numbers, and hyphens"
            )

        if normalized.startswith("-") or normalized.endswith("-"):
            raise ValueError(
                "github_username cannot start or end with a hyphen"
            )

        if "--" in normalized:
            raise ValueError(
                "github_username cannot contain consecutive hyphens"
            )

        return normalized

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "UserProfileUpdate":
        if not self.model_fields_set:
            raise ValueError(
                "At least one profile field must be provided"
            )

        return self