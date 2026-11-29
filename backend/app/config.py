"""Application settings, read from environment variables (or backend/.env)."""
from __future__ import annotations

import logging
import secrets
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

log = logging.getLogger("disaster.config")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Disaster & Emergency Monitoring System"
    app_version: str = "1.0.0"
    environment: str = "development"  # development | production

    # Database: SQLite works with zero setup; use a PostgreSQL URL (e.g. Supabase) in production.
    database_url: str = "sqlite:///./disaster_monitor.db"
    auto_create_tables: bool = True  # dev convenience; in production run `alembic upgrade head`

    # Security
    secret_key: str = Field(default="", description="JWT signing key. REQUIRED in production.")
    access_token_expire_minutes: int = 60 * 12
    admin_email: str = "admin@example.com"
    admin_password: str = ""  # if empty, no admin is created automatically
    reviewer_email: str = ""
    reviewer_password: str = ""
    public_read: bool = True  # allow viewing dashboards without logging in

    # CORS: comma separated list of allowed frontend origins
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    cors_origin_regex: str = ""  # e.g. https://.*\.vercel\.app for preview deployments

    # Demo data
    seed_demo_data: bool = True

    # Optional official-API integration (Bluesky). Leave empty to disable.
    bluesky_handle: str = ""
    bluesky_app_password: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sqlalchemy_url(self) -> str:
        url = self.database_url
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        if url.startswith("postgresql://"):
            url = "postgresql+psycopg2://" + url[len("postgresql://"):]
        return url

    @property
    def is_sqlite(self) -> bool:
        return self.sqlalchemy_url.startswith("sqlite")

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    if not s.secret_key:
        if s.is_production:
            raise RuntimeError("SECRET_KEY must be set when ENVIRONMENT=production")
        s.secret_key = secrets.token_urlsafe(48)
        log.warning("SECRET_KEY not set - generated a temporary one (logins reset on every restart).")
    return s
