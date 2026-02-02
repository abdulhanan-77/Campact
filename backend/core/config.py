"""
Central configuration for Camp Impact backend.

All API keys, URLs, and secrets are loaded from environment variables only.
No literal API keys or URLs in this file or anywhere else in the codebase.
"""

from __future__ import annotations

import os
from typing import Optional


def _get_env(key: str, default: Optional[str] = None) -> Optional[str]:
    """Read a single env var; return default if missing or empty."""
    value = os.environ.get(key)
    return value if value else default


class Settings:
    """
    Application settings loaded from environment variables.
    Used by integrations, jobs, and API; single source for all config.
    """

    # Database (Supabase): API URL + key for Supabase client, or DATABASE_URL for SQLAlchemy/Alembic)
    supabase_url: Optional[str] = None
    supabase_key: Optional[str] = None
    database_url: Optional[str] = None  # Direct Postgres URL for Alembic/SQLAlchemy (Supabase: Settings -> Database)

    # External APIs
    apify_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    openrouter_model: str = "anthropic/claude-3-haiku"  # Override with OPENROUTER_MODEL for smaller/faster models
    instantly_api_key: Optional[str] = None

    # Optional
    google_credentials_path: Optional[str] = None
    jwt_secret: Optional[str] = None
    sentry_dsn: Optional[str] = None

    # Application
    backend_port: int = 8000
    frontend_url: str = "http://localhost:3000"
    log_level: str = "INFO"

    def __init__(self) -> None:
        self.supabase_url = _get_env("SUPABASE_URL")
        self.supabase_key = _get_env("SUPABASE_KEY")
        self.database_url = _get_env("DATABASE_URL")
        self.apify_api_key = _get_env("APIFY_API_KEY")
        self.openrouter_api_key = _get_env("OPENROUTER_API_KEY")
        self.openrouter_model = _get_env("OPENROUTER_MODEL") or "anthropic/claude-3-haiku"
        self.instantly_api_key = _get_env("INSTANTLY_API_KEY")
        self.google_credentials_path = _get_env("GOOGLE_CREDENTIALS_PATH")
        self.jwt_secret = _get_env("JWT_SECRET")
        self.sentry_dsn = _get_env("SENTRY_DSN")
        _port = _get_env("BACKEND_PORT")
        self.backend_port = int(_port) if _port else 8000
        self.frontend_url = _get_env("FRONTEND_URL") or "http://localhost:3000"
        self.log_level = _get_env("LOG_LEVEL") or "INFO"


# Single instance; import and use settings from here
settings = Settings()
