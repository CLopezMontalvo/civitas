"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from functools import lru_cache

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict

    class Settings(BaseSettings):
        """Settings backed by pydantic-settings."""

        model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8",
            extra="ignore",
        )

        database_url: str = "postgresql+asyncpg://civitas:civitas_secret_2026@db:5432/civitas_db"
        jwt_secret_key: str = "change_me_in_production_civitas_jwt_2026"
        jwt_algorithm: str = "HS256"
        access_token_expire_minutes: int = 1440
        fiscal_year: str = "2025/2026"
        use_catalog_fallback: bool = True
        cors_origins: str = "http://localhost:4200,http://127.0.0.1:4200"

        @property
        def cors_origin_list(self) -> list[str]:
            return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

except ImportError:
    from dataclasses import dataclass

    @dataclass
    class Settings:  # type: ignore[no-redef]
        """Lightweight fallback Settings when pydantic-settings is absent."""

        database_url: str = os.getenv(
            "DATABASE_URL",
            "postgresql+asyncpg://civitas:civitas_secret_2026@db:5432/civitas_db",
        )
        jwt_secret_key: str = os.getenv(
            "JWT_SECRET_KEY",
            "change_me_in_production_civitas_jwt_2026",
        )
        jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
        access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
        fiscal_year: str = os.getenv("FISCAL_YEAR", "2025/2026")
        use_catalog_fallback: bool = os.getenv("USE_CATALOG_FALLBACK", "true").lower() == "true"
        cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:4200,http://127.0.0.1:4200")

        @property
        def cors_origin_list(self) -> list[str]:
            return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
