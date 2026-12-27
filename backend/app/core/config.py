"""Application settings loaded from environment variables or a local .env file."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Central application settings."""
    app_name: str = "IKS App API"
    app_version: str = "0.1.0"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = []
    astronomy_ephemeris_path: str | None = None
    astronomy_ephemeris_sha256: str | None = None
    astronomy_provider_enabled: bool = False
    panchang_preview_enabled: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
