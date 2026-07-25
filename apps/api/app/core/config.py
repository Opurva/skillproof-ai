"""
Central application configuration.

All environment variables the backend depends on are declared here via
pydantic-settings. Nothing else in the codebase should call `os.environ`
directly — import `get_settings()` instead so config stays centralized,
typed, and testable.
"""

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Obviously-insecure placeholder — never valid in production. Settings still
# needs *some* default so `Settings()` remains importable in dev/tests without
# extra setup (every module in this codebase calls get_settings() at import
# time). The model validator below refuses to boot with this value — or with
# any secret under the minimum length — when APP_ENV is "production".
_INSECURE_DEFAULT_JWT_SECRET = "dev-insecure-secret-change-me"
_MIN_PRODUCTION_JWT_SECRET_LENGTH = 32


class Settings(BaseSettings):
    """Strongly-typed application settings, populated from environment variables."""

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
        default="postgresql+asyncpg://skillproof:changeme_dev_only@postgres:5432/skillproof",
        alias="DATABASE_URL",
    )

    # --- Redis / Celery ---
    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")
    celery_broker_url: str = Field(default="redis://redis:6379/1", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(
        default="redis://redis:6379/2", alias="CELERY_RESULT_BACKEND"
    )

    # --- Authentication (JWT) ---
    # JWT_SECRET_KEY has no production-safe default — see
    # validate_production_jwt_secret below, which refuses to start in
    # production with the placeholder or with a too-short secret.
    jwt_secret_key: str = Field(
        default=_INSECURE_DEFAULT_JWT_SECRET, alias="JWT_SECRET_KEY"
    )
    # Only HS256 is supported by this application (see
    # validate_jwt_algorithm below) — not an arbitrary environment-configured
    # algorithm, to avoid ever accidentally accepting "none" or a mismatched
    # asymmetric algorithm.
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(
        default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES", gt=0
    )

    # --- CORS ---
    # Raw comma-separated string from the environment; parsed into a list below.
    backend_cors_origins: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        alias="BACKEND_CORS_ORIGINS",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse BACKEND_CORS_ORIGINS into a clean list of origins.

        Handles extra whitespace and trailing commas gracefully so a
        slightly malformed .env value doesn't crash CORS middleware setup.
        """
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
        allowed = {"development", "test", "staging", "production"}
        if value not in allowed:
            raise ValueError(f"APP_ENV must be one of {allowed}, got '{value}'")
        return value

    @field_validator("jwt_algorithm")
    @classmethod
    def validate_jwt_algorithm(cls, value: str) -> str:
        if value != "HS256":
            raise ValueError(
                f"JWT_ALGORITHM must be 'HS256' (the only algorithm this "
                f"application supports), got '{value}'"
            )
        return value

    @model_validator(mode="after")
    def validate_production_jwt_secret(self) -> "Settings":
        if self.app_env == "production":
            secret = self.jwt_secret_key.strip()
            if secret == _INSECURE_DEFAULT_JWT_SECRET:
                raise ValueError(
                    "JWT_SECRET_KEY must be set to a real secret when "
                    "APP_ENV=production (the development placeholder is not allowed)."
                )
            if len(secret) < _MIN_PRODUCTION_JWT_SECRET_LENGTH:
                raise ValueError(
                    f"JWT_SECRET_KEY must be at least "
                    f"{_MIN_PRODUCTION_JWT_SECRET_LENGTH} non-whitespace characters "
                    "when APP_ENV=production."
                )
        return self


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (env is read once per process)."""
    return Settings()
