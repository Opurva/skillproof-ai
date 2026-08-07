"""
Central application configuration.

All environment variables the backend depends on are declared here via
pydantic-settings. Nothing else in the codebase should call os.environ
directly.
"""

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_INSECURE_DEFAULT_JWT_SECRET = "dev-insecure-secret-change-me"
_MIN_PRODUCTION_JWT_SECRET_LENGTH = 32


class Settings(BaseSettings):
    """Strongly typed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- General ---
    app_env: str = Field(default="development", alias="APP_ENV")
    app_name: str = Field(default="skillproof-api", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")

    # --- Database ---
    database_url: str = Field(
        default=(
            "postgresql+asyncpg://skillproof:"
            "changeme_dev_only@postgres:5432/skillproof"
        ),
        alias="DATABASE_URL",
    )

    # --- Redis / Celery ---
    redis_url: str = Field(
        default="redis://redis:6379/0",
        alias="REDIS_URL",
    )
    celery_broker_url: str = Field(
        default="redis://redis:6379/1",
        alias="CELERY_BROKER_URL",
    )
    celery_result_backend: str = Field(
        default="redis://redis:6379/2",
        alias="CELERY_RESULT_BACKEND",
    )

    # --- Authentication ---
    jwt_secret_key: str = Field(
        default=_INSECURE_DEFAULT_JWT_SECRET,
        alias="JWT_SECRET_KEY",
    )
    jwt_algorithm: str = Field(
        default="HS256",
        alias="JWT_ALGORITHM",
    )
    access_token_expire_minutes: int = Field(
        default=30,
        alias="ACCESS_TOKEN_EXPIRE_MINUTES",
        gt=0,
    )

    # --- GitHub REST API ---
    github_api_base_url: str = Field(
        default="https://api.github.com",
        alias="GITHUB_API_BASE_URL",
    )
    github_api_version: str = Field(
        default="2026-03-10",
        alias="GITHUB_API_VERSION",
    )
    github_api_token: str | None = Field(
        default=None,
        alias="GITHUB_API_TOKEN",
    )
    github_request_timeout_seconds: float = Field(
        default=15.0,
        alias="GITHUB_REQUEST_TIMEOUT_SECONDS",
        gt=0,
        le=60,
    )

    # --- CORS ---
    backend_cors_origins: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        alias="BACKEND_CORS_ORIGINS",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        if not self.backend_cors_origins:
            return []

        return [
            origin.strip()
            for origin in self.backend_cors_origins.split(",")
            if origin.strip()
        ]

    @field_validator("app_env")
    @classmethod
    def validate_app_env(cls, value: str) -> str:
        allowed = {
            "development",
            "test",
            "staging",
            "production",
        }

        if value not in allowed:
            raise ValueError(
                f"APP_ENV must be one of {allowed}, got '{value}'"
            )

        return value

    @field_validator("jwt_algorithm")
    @classmethod
    def validate_jwt_algorithm(cls, value: str) -> str:
        if value != "HS256":
            raise ValueError(
                "JWT_ALGORITHM must be 'HS256', "
                f"got '{value}'"
            )

        return value

    @field_validator("github_api_token")
    @classmethod
    def normalize_github_token(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        normalized = value.strip()
        return normalized or None

    @model_validator(mode="after")
    def validate_production_jwt_secret(self) -> "Settings":
        if self.app_env == "production":
            secret = self.jwt_secret_key.strip()

            if secret == _INSECURE_DEFAULT_JWT_SECRET:
                raise ValueError(
                    "JWT_SECRET_KEY must be changed in production."
                )

            if len(secret) < _MIN_PRODUCTION_JWT_SECRET_LENGTH:
                raise ValueError(
                    "JWT_SECRET_KEY must be at least "
                    f"{_MIN_PRODUCTION_JWT_SECRET_LENGTH} characters."
                )

        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()