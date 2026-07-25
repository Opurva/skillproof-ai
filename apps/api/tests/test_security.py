"""Unit tests for password hashing and JWT utilities.

No database, Redis, Celery, or network access required — these test
app.core.security in isolation.
"""

from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

settings = get_settings()


# --- Password hashing ---

def test_password_can_be_hashed() -> None:
    hashed = hash_password("correct horse battery staple")
    assert isinstance(hashed, str)
    assert len(hashed) > 0


def test_hash_differs_from_plaintext() -> None:
    plain = "correct horse battery staple"
    assert hash_password(plain) != plain


def test_correct_password_verifies() -> None:
    plain = "correct horse battery staple"
    hashed = hash_password(plain)
    assert verify_password(plain, hashed) is True


def test_incorrect_password_does_not_verify() -> None:
    hashed = hash_password("correct horse battery staple")
    assert verify_password("wrong password", hashed) is False


def test_invalid_hash_safely_returns_false() -> None:
    assert verify_password("anything", "not-a-real-hash") is False


# --- JWT access token creation ---

def test_access_token_can_be_created_and_decoded() -> None:
    token = create_access_token(subject="user-123")
    payload = decode_access_token(token)

    assert payload is not None
    assert payload.sub == "user-123"
    assert payload.type == "access"


def test_create_access_token_rejects_empty_subject() -> None:
    with pytest.raises(ValueError):
        create_access_token(subject="")


def test_create_access_token_rejects_whitespace_only_subject() -> None:
    with pytest.raises(ValueError):
        create_access_token(subject="   ")


def test_zero_duration_expiry_produces_already_expired_token() -> None:
    # timedelta(0) is falsy but must still be honored explicitly (not
    # silently replaced by the default expiry) — see the `is not None`
    # check in create_access_token. A zero-duration token is expected to
    # already be expired by the time decode_access_token runs.
    token = create_access_token(subject="user-123", expires_delta=timedelta(seconds=0))
    assert decode_access_token(token) is None


# --- JWT access token decoding ---

def test_expired_token_returns_none() -> None:
    token = create_access_token(subject="user-123", expires_delta=timedelta(minutes=-1))
    assert decode_access_token(token) is None


def test_malformed_token_returns_none() -> None:
    assert decode_access_token("not.a.jwt") is None


def test_token_signed_with_wrong_secret_returns_none() -> None:
    now = datetime.now(timezone.utc)
    bad_token = jwt.encode(
        {
            "sub": "user-123",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "type": "access",
        },
        "a-completely-different-secret",
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(bad_token) is None


def test_token_with_missing_sub_returns_none() -> None:
    # Otherwise-valid iat/exp/type claims, so this test proves the
    # missing-subject rule specifically rather than failing for an
    # unrelated reason.
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(token) is None


def test_token_with_whitespace_only_sub_returns_none() -> None:
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": "   ",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(token) is None


def test_token_with_incorrect_type_returns_none() -> None:
    # Otherwise-valid sub/iat/exp claims, so this test proves the
    # type-check rule specifically.
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": "user-123",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "type": "refresh",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(token) is None


def test_token_missing_exp_returns_none() -> None:
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": "user-123",
            "iat": now,
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(token) is None


def test_token_missing_iat_returns_none() -> None:
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": "user-123",
            "exp": now + timedelta(minutes=5),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert decode_access_token(token) is None
