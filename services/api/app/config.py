"""Configuration settings for Nawayah API service.

Loads environment variables with validation using pydantic-settings.
Provides production-ready defaults and dynamic path resolution.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _resolve_project_root() -> Path:
    """Find the project root containing packages/ or .env.example."""
    current = Path(__file__).resolve().parent
    for _ in range(6):
        if (current / "packages" / "shared").exists() or (current / ".env.example").exists():
            return current
        current = current.parent
    return Path.cwd().resolve()


PROJECT_ROOT = _resolve_project_root()


class Settings(BaseSettings):
    """Application settings with environment variable fallback and validation."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Project metadata ---
    APP_NAME: str = "Nawayah API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # --- Database ---
    DATABASE_URL: str = "postgresql+asyncpg://nawayah:nawayah_dev@localhost:5432/nawayah"
    DATABASE_URL_SYNC: str = "postgresql://nawayah:nawayah_dev@localhost:5432/nawayah"
    POSTGRES_USER: str = "nawayah"
    POSTGRES_PASSWORD: str = "nawayah_dev"
    POSTGRES_DB: str = "nawayah"

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- API Server ---
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_CORS_ORIGINS: Union[List[str], str] = ["http://localhost:3000"]
    SECRET_KEY: str = "change-me-in-production-use-a-real-secret"

    # --- LLM Provider (openai | azure_openai | mock) ---
    LLM_PROVIDER: str = "mock"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o"
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_DEPLOYMENT: str = ""
    AZURE_OPENAI_API_VERSION: str = "2024-02-01"

    # --- Frontend / Demo ---
    NEXT_PUBLIC_API_URL: str = "http://localhost:8000"
    NEXT_PUBLIC_DEFAULT_LOCALE: str = "ar"
    ENABLE_WEBGL: bool = True
    DEMO_MODE: bool = True

    # --- Resolved asset paths ---
    ACTION_LIBRARY_PATH: Path = Field(
        default_factory=lambda: PROJECT_ROOT / "packages" / "shared" / "action-library" / "actions.json"
    )
    RULES_DIR: Path = Field(
        default_factory=lambda: PROJECT_ROOT / "services" / "rules" / "rules"
    )
    I18N_DIR: Path = Field(
        default_factory=lambda: PROJECT_ROOT / "packages" / "shared" / "i18n"
    )

    @field_validator("API_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """Parse CORS origins from json string or comma-separated string."""
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                try:
                    return json.loads(v)
                except Exception:
                    pass
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v


settings = Settings()
