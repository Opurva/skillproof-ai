"""
Pydantic schemas for the User resource.

Scope note (Module 1 - Part 1): these schemas describe the *shape* of
user data for future use by services/endpoints — no endpoint exists yet
that uses them. `UserCreate` intentionally accepts a plaintext `password`
field (not `hashed_password`) since hashing is an application-layer
concern that belongs to Module 1 - Part 2; nothing in this module hashes
it, stores it, or otherwise processes it.

`UserRead` deliberately excludes `hashed_password` — it must never appear
in an API response.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    """Fields common to reading and creating a user — no credentials."""

    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    full_name: str = Field(min_length=1, max_length=150)
    avatar_url: str | None = Field(default=None, max_length=2048)
    github_username: str | None = Field(default=None, max_length=100)


class UserCreate(UserBase):
    """Input shape for creating a user.

    Carries a plaintext `password`, never `hashed_password` — hashing is
    performed by the service layer introduced in Module 1 - Part 2, not
    here. This schema only describes the input contract.
    """

    password: str = Field(min_length=8, max_length=128)


class UserRead(UserBase):
    """Output shape for returning a user. Never includes hashed_password."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    is_verified: bool
    role: str
    plan: str
    last_login: datetime | None
    created_at: datetime
    updated_at: datetime
