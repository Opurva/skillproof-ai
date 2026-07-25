"""Pydantic schemas for authentication tokens.

Scope note (Module 1 - Part 2): only the JWT payload shape lives here.
Login/registration request-response schemas are out of scope for this
part and will be added alongside the actual auth endpoints.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class TokenPayload(BaseModel):
    """Decoded JWT access token claims."""

    sub: str
    exp: datetime
    iat: datetime
    type: Literal["access"]
