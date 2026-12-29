from app.config import Settings
from app.providers.llm import get_llm


def test_default_model(settings):
    assert settings.llm_model == "gpt-4o-mini"


def test_chunk_configuration(settings):
    assert settings.chunk_size == 300
    assert settings.chunk_overlap == 50
    assert settings.top_k == 2


def test_environment_override(monkeypatch):
    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "sk-test-not-a-real-key",
    )

    monkeypatch.setenv(
        "LLM_MODEL",
        "gpt-4o",
    )

    settings = Settings(_env_file=None)

    assert settings.llm_model == "gpt-4o"


def test_api_key_is_hidden(settings):
    representation = repr(settings.openai_api_key)

    assert "sk-test-not-a-real-key" not in representation


def test_llm_uses_configured_model(settings):
    llm = get_llm(settings)

    assert llm.model_name == "gpt-4o-mini"
    assert llm.temperature == 0
