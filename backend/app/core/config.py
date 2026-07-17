"""
Application configuration module for the ARGUS backend.

Loads, validates, and exposes all environment variables via a Pydantic Settings
model. A single cached singleton instance is accessed throughout the application
via ``get_settings()`` or the pre-built ``settings`` constant.

Design decisions:
- All required secrets (SECRET_KEY, POSTGRES_PASSWORD) cause an immediate
  startup failure with a descriptive error if missing.
- Computed DSN properties are derived from individual components so that
  credentials never need to be duplicated in the environment.
- ``lru_cache`` ensures the Settings object is constructed exactly once per
  process, preventing repeated disk reads and validation overhead.
"""

from enum import Enum
from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Supported deployment environments."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """
    Central configuration for the ARGUS backend.

    Attributes are sourced from environment variables (case-insensitive) and
    the optional ``.env`` file in the working directory.  Missing values for
    fields without defaults raise a ``ValidationError`` at startup.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # =========================================================================
    # Application metadata
    # =========================================================================
    APP_NAME: str = "ARGUS Backend"
    APP_VERSION: str = "0.1.0"
    APP_DESCRIPTION: str = (
        "ARGUS — AI-powered Risk Guardian for Unified Safety. "
        "Industrial Safety Intelligence Platform."
    )
    ENVIRONMENT: Environment = Environment.DEVELOPMENT
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # =========================================================================
    # Server
    # =========================================================================
    HOST: str = "0.0.0.0"
    PORT: int = Field(default=8000, ge=1, le=65535)
    WORKERS: int = Field(default=1, ge=1)
    RELOAD: bool = False

    # =========================================================================
    # PostgreSQL
    # =========================================================================
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = Field(default=5432, ge=1, le=65535)
    POSTGRES_USER: str = "argus"
    POSTGRES_PASSWORD: str  # Required — no default
    POSTGRES_DB: str = "argus_db"
    POSTGRES_POOL_SIZE: int = Field(default=10, ge=1, le=100)
    POSTGRES_MAX_OVERFLOW: int = Field(default=20, ge=0, le=100)
    POSTGRES_POOL_TIMEOUT: int = Field(default=30, ge=1)
    POSTGRES_POOL_RECYCLE: int = Field(default=1800, ge=60)

    # =========================================================================
    # Redis
    # =========================================================================
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = Field(default=6379, ge=1, le=65535)
    REDIS_PASSWORD: str | None = None
    REDIS_DB: int = Field(default=0, ge=0, le=15)
    REDIS_MAX_CONNECTIONS: int = Field(default=50, ge=1)
    REDIS_SOCKET_TIMEOUT: int = Field(default=5, ge=1)
    REDIS_SOCKET_CONNECT_TIMEOUT: int = Field(default=5, ge=1)

    # =========================================================================
    # JWT / Security
    # =========================================================================
    SECRET_KEY: str  # Required — no default; generate with: openssl rand -hex 32
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60, ge=1)
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, ge=1)

    # =========================================================================
    # CORS
    # =========================================================================
    CORS_ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOWED_METHODS: list[str] = ["*"]
    CORS_ALLOWED_HEADERS: list[str] = ["*"]

    # =========================================================================
    # Logging
    # =========================================================================
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # "json" | "console"

    # =========================================================================
    # Field validators
    # =========================================================================

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        """Ensure LOG_LEVEL is a recognised Python logging level name."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        normalised = value.upper()
        if normalised not in valid_levels:
            raise ValueError(
                f"LOG_LEVEL must be one of {sorted(valid_levels)}, received '{value}'"
            )
        return normalised

    @field_validator("LOG_FORMAT")
    @classmethod
    def validate_log_format(cls, value: str) -> str:
        """Ensure LOG_FORMAT is either 'json' or 'console'."""
        valid_formats = {"json", "console"}
        normalised = value.lower()
        if normalised not in valid_formats:
            raise ValueError(
                f"LOG_FORMAT must be one of {sorted(valid_formats)}, received '{value}'"
            )
        return normalised

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        """Reject obviously insecure placeholder secret keys."""
        weak_keys = {"secret", "changeme", "password", "your_secret_key"}
        if value.lower() in weak_keys or len(value) < 32:
            raise ValueError(
                "SECRET_KEY is insecure. Generate a strong key with: "
                "openssl rand -hex 32"
            )
        return value

    # =========================================================================
    # Computed connection string properties
    # =========================================================================

    @property
    def database_url(self) -> str:
        """
        Async PostgreSQL DSN for SQLAlchemy (asyncpg driver).

        Used by ``app.database.session`` to create the async engine.
        """
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def database_url_sync(self) -> str:
        """
        Synchronous PostgreSQL DSN (psycopg2 driver).

        Used by Alembic migration scripts which cannot use async engines.
        """
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def redis_url(self) -> str:
        """Redis connection URL derived from individual host/port/auth settings."""
        if self.REDIS_PASSWORD:
            return (
                f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}"
                f":{self.REDIS_PORT}/{self.REDIS_DB}"
            )
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # =========================================================================
    # Convenience predicates
    # =========================================================================

    @property
    def is_production(self) -> bool:
        """Return ``True`` when the application is running in production mode."""
        return self.ENVIRONMENT == Environment.PRODUCTION

    @property
    def is_development(self) -> bool:
        """Return ``True`` when the application is running in development mode."""
        return self.ENVIRONMENT == Environment.DEVELOPMENT

    @property
    def is_staging(self) -> bool:
        """Return ``True`` when the application is running in staging mode."""
        return self.ENVIRONMENT == Environment.STAGING


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Return the cached application settings singleton.

    The ``lru_cache`` decorator ensures that ``Settings()`` is constructed
    exactly once — environment variables are read and validated on first call,
    and the result is reused for all subsequent calls within the same process.

    Returns:
        Settings: The validated, fully-constructed application configuration.

    Raises:
        pydantic.ValidationError: If any required variable is missing or any
            validator fails. The application will not start in this case.
    """
    return Settings()


# Module-level singleton for direct import convenience.
# Prefer injecting ``get_settings`` via FastAPI's ``Depends`` in route handlers.
settings: Settings = get_settings()
