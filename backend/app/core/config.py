from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Project MAC26i API"
    environment: str = "development"
    database_url: str = "sqlite+aiosqlite:///./mac_local.db"
    sqlite_fallback_url: str = "sqlite+aiosqlite:///./mac_local.db"
    qdrant_url: str = "http://localhost:6333"
    openai_api_key: str | None = None
    enable_live_fetch: bool = False
    frontend_origin: str = "http://127.0.0.1:5173"
    storage_root: str = Field(default="app/storage")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def effective_database_url(self) -> str:
        return self.database_url or self.sqlite_fallback_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
