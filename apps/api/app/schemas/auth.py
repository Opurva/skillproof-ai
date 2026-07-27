"""Pydantic schemas for authentication tokens and registration.

Scope note (Module 1 - Part 2 added TokenPayload only). Module 1 - Part 3
adds `RegisterRequest` — the registration endpoint's input schema. The
endpoint's response reuses `schemas.user.UserRead` directly rather than a
new response schema, since that already excludes `hashed_password`.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


class TokenPayload(BaseModel):
    """Decoded JWT access token claims."""

    sub: str
    exp: datetime
    iat: datetime
    type: Literal["access"]


class RegisterRequest(BaseModel):
    """Input schema for POST /api/v1/auth/register.

    Deliberately narrower than `schemas.user.UserCreate` — that schema
    requires a client-supplied `username`, but this endpoint's request
    body intentionally does not collect one (see
    `AuthService._generate_username` for how a username is derived
    server-side instead).
    """

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=150)

    @field_validator("full_name")
    @classmethod
    def strip_and_validate_full_name(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("full_name must not be blank")
        return stripped

