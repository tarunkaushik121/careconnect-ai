import pytest

from app.config import Settings


@pytest.fixture
def settings(monkeypatch):
    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "sk-test-not-a-real-key",
    )

    return Settings(
        _env_file=None,
        llm_model="gpt-4o-mini",
        embedding_model="text-embedding-3-small",
        chunk_size=300,
        chunk_overlap=50,
        top_k=2,
    )
