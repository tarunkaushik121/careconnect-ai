
from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenAI configuration
    openai_api_key: SecretStr = Field(min_length=1)
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    # Chunking configuration
    chunk_size: int = Field(default=800, gt=0)
    chunk_overlap: int = Field(default=150, ge=0)
    chunk_strategy: str = "recursive"

    # Retrieval configuration
    top_k: int = Field(default=4, gt=0)

    # Chroma configuration
    chroma_path: str = "storage/chroma"
    collection_name: str = "careconnect"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
