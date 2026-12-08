"""Application configuration loaded from environment variables / `.env`."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Anchor .env relative to this file so it works regardless of the current cwd.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    """Typed application settings.

    Values are read from environment variables first, then from ``.env``.
    Required fields intentionally have no default so a missing configuration
    fails fast at startup instead of silently using an unsafe value.
    """

    # --- Database -------------------------------------------------------
    DATABASE_URL: str
    # Optional privileged URL used only by Alembic migrations. The runtime
    # app user must not be able to run DDL.
    MIGRATION_DATABASE_URL: str | None = None

    # --- Security -------------------------------------------------------
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    # When set, write endpoints require an ``X-API-Key`` header.
    # Leave empty to disable the check in local development.
    API_KEY: str = ""

    # --- Application ----------------------------------------------------
    PROJECT_NAME: str = "Product Management API"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    SQL_ECHO: bool = False
    API_V1_STR: str = "/api/v1"

    # --- CORS -----------------------------------------------------------
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @property
    def cors_origins(self) -> list[str]:
        """Return the comma-separated CORS origins as a clean list."""
        return [o.strip() for o in self.BACKEND_CORS_ORIGINS.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        """Return ``True`` when running with ``ENVIRONMENT=production``."""
        return self.ENVIRONMENT.lower() == "production"


settings = Settings()
