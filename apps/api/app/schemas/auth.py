"""Pydantic schemas for authentication requests and tokens.

Module 1 - Part 2 introduced TokenPayload.
Module 1 - Part 3 introduced RegisterRequest.
Module 1 - Part 4 introduces LoginRequest and TokenResponse.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


class TokenPayload(BaseModel):
    """Decoded JWT access-token claims."""

    sub: str
    exp: datetime
    iat: datetime
    type: Literal["access"]


class RegisterRequest(BaseModel):
    """Input schema for POST /api/v1/auth/register."""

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


class LoginRequest(BaseModel):
    """Input schema for POST /api/v1/auth/login.

    Login does not enforce registration password-complexity rules.
    It only ensures that a password value was provided and that its
    maximum length remains compatible with registration.
    """

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """Successful authentication response containing a JWT access token."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(gt=0)