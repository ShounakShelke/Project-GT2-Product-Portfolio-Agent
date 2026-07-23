# config.py

**Path:** `apps\backend\app\core\config.py`

## Imports
- `functools`
- `os`
- `pydantic`
- `pydantic_settings`

## Classes
- `Settings`

## Functions
- `get_settings`
- `effective_database_url`

## Source Code
```python
from functools import lru_cache
import os

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DRAF API"
    environment: str = "development"
    database_url: str = "sqlite+aiosqlite:///./draf_local.db"
    sqlite_fallback_url: str = "sqlite+aiosqlite:///./draf_local.db"
    qdrant_url: str = "http://localhost:6333"
    neo4j_uri: str | None = None
    neo4j_username: str | None = Field(default=None, validation_alias=AliasChoices("NEO4J_USERNAME", "NEO4J_USER", "neo4j_username", "neo4j_user"))
    neo4j_password: str | None = None
    neo4j_database: str = "productdetails"
    neo4j_max_connection_pool_size: int = 50
    neo4j_connection_timeout: float = 10.0
    graph_query_cache_ttl_seconds: int = 300
    graph_retry_attempts: int = 3
    graph_retry_backoff_seconds: float = 0.5
    graph_default_hop_depth: int = 2
    graph_sync_state_path: str = "app/storage/graph_sync_state.json"
    openai_api_key: str | None = None
    tavily_api_key: str | None = None
    firecrawl_api_key: str | None = None
    gemini_api_key: str | None = None
    groq_api_key: str | None = None
    google_cse_api_key: str | None = None
    google_cse_id: str | None = None
    search_primary_provider: str = "tavily"
    search_secondary_provider: str = "firecrawl"
    llm_primary_provider: str = "gemini"
    llm_fallback_provider: str = "groq"
    gemini_model: str = "gemini-2.0-flash"
    groq_model: str = "llama-3.3-70b-versatile"
    live_provider_timeout: float = 10.0
    live_search_result_limit: int = 5
    image_search_result_limit: int = 8
    enable_live_fetch: bool = False
    enable_gemini_vision_validation: bool = False
    frontend_origin: str = "http://127.0.0.1:5173"
    storage_root: str = Field(default="app/storage")

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", "../../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


    @property
    def effective_database_url(self) -> str:
        return self.database_url or self.sqlite_fallback_url


@lru_cache
def get_settings() -> Settings:
    return Settings()



```
