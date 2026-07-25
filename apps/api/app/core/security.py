"""
Password hashing and JWT access-token utilities.

Scope note (Module 1 - Part 2): this module only provides the
cryptographic primitives — hashing/verifying passwords and
creating/decoding JWT access tokens. It does not query the database,
issue tokens over HTTP, or handle refresh tokens/cookies; those are
later parts of Module 1.

Security posture:
- Password hashing uses pwdlib's recommended Argon2 configuration via
  `PasswordHash.recommended()` rather than hand-tuned parameters, so the
  library's own security defaults are trusted and kept up to date on
  upgrade.
- JWT decoding always verifies signature, expiration, and algorithm
  (`algorithms=[settings.jwt_algorithm]` — never a wildcard; `HS256` is
  also enforced at the settings layer, see core/config.py). Both `exp`
  and `iat` are required claims — a token missing either is rejected.
  Decoding additionally checks the `type` claim is exactly "access" and
  `sub` is a non-empty, non-whitespace string. Any failure — expired,
  malformed, wrong signature, wrong algorithm, wrong type, missing or
  blank subject, missing exp/iat — returns `None` rather than raising,
  so callers can't accidentally leak internal JWT error details by
  mishandling an exception.
"""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.schemas.auth import TokenPayload

settings = get_settings()

_password_hash = PasswordHash.recommended()

TOKEN_TYPE_ACCESS = "access"


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2. Never logs or stores the input."""
    return _password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored hash.

    Returns False for any malformed/invalid hash rather than raising —
    callers (e.g. login) should treat "hash unreadable" identically to
    "password didn't match", not as a distinct error condition.
    """
    try:
        return _password_hash.verify(plain_password, hashed_password)
    except Exception:  # noqa: BLE001 - intentional: malformed hash must fail safely, not raise
        return False


def create_access_token(subject: str, expires_delta: timedelta | None = None) -> str:
    """Create a signed JWT access token for the given subject (typically a user id).

    Raises:
        ValueError: if `subject` is empty or whitespace-only. A token
            with no meaningful subject would still encode/decode
            "successfully" but would be a useless — and dangerous —
            identity claim, so this is rejected at creation time rather
            than left for the caller to notice later.
    """
    clean_subject = subject.strip()
    if not clean_subject:
        raise ValueError("subject must not be empty or whitespace-only")

    now = datetime.now(timezone.utc)
    # Explicit `is not None` check rather than `expires_delta or default`:
    # timedelta(0) is falsy, and a caller explicitly passing a zero-duration
    # delta (e.g. to construct an already-expired token for testing) must
    # not silently fall back to the default expiry.
    if expires_delta is not None:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {
        "sub": clean_subject,
        "iat": now,
        "exp": expire,
        "type": TOKEN_TYPE_ACCESS,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> TokenPayload | None:
    """Decode and validate a JWT access token.

    Returns None for any invalid token: bad signature, wrong/absent
    algorithm, expired, missing `exp`/`iat`, wrong `type`, or
    missing/blank `sub`. Never raises and never leaks the underlying
    PyJWT exception to the caller.
    """
    try:
        raw_payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["exp", "iat", "sub"]},
        )
    except jwt.PyJWTError:  # noqa: BLE001 - intentional: all decode failures collapse to None
        return None

    if raw_payload.get("type") != TOKEN_TYPE_ACCESS:
        return None

    subject = raw_payload.get("sub")
    if not isinstance(subject, str) or not subject.strip():
        return None

    try:
        return TokenPayload(**raw_payload)
    except Exception:  # noqa: BLE001 - malformed claim shape must also fail safely
        return None
