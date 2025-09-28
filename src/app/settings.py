from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List, Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    MODEL_TYPE: str = Field("ollama", pattern="^(ollama|azure|gemini)$")
    EMBED_BACKEND: Optional[str] = Field(None)

    OLLAMA_BASE_URL: str | None = None
    OLLAMA_MODEL: str = "llama3.1"
    OLLAMA_EMBED: str = "mxbai-embed-large"

    AOAI_ENDPOINT: str | None = None
    AOAI_API_KEY: str | None = None
    AOAI_DEPLOYMENT_CHAT: str | None = None
    AOAI_DEPLOYMENT_EMBED: str | None = None
    AOAI_API_VERSION: str = "2024-02-15-preview"

    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-1.5-pro"

    SENTENCE_TRANSFORMERS_MODEL: str = "all-MiniLM-L6-v2"

    CHROMA_PERSIST_DIR: str = ".chroma"

    DATABASE_URL: str = "sqlite+aiosqlite:///./app.db"

    BOT_APP_ID: str | None = None
    BOT_APP_PASSWORD: str | None = None
    BOT_TENANT_ID: str | None = None
    BOT_OAUTH_CONNECTION_NAME: str | None = None

    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    RAG_CHUNK_SIZE: int = 1000
    RAG_CHUNK_OVERLAP: int = 180

    RERANK_CROSS_ENCODER: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    LOG_LEVEL: str = "INFO"

    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse comma-separated origins into list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore
