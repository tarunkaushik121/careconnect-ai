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

    openai_api_key: SecretStr = Field(min_length=1)

    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k: int = 4

    chroma_path: str = "storage/chroma"
    collection_name: str = "careconnect"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
