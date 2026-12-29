import streamlit as st
from streamlit.testing.v1 import AppTest

from app.config import ROOT, get_settings

APP_PATH = str(ROOT / "ui" / "streamlit_app.py")


class FakeVectorStore:
    def get(self, include=None):
        return {
            "ids": [],
            "metadatas": [],
        }


class FakeGraph:
    def invoke(self, state):
        return {
            "route": "chat",
            "answer": "Hello from CareConnect AI!",
            "documents": [],
        }


def test_streamlit_chat(monkeypatch):
    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "sk-test-not-a-real-key",
    )

    # Replace external integrations with fakes.
    monkeypatch.setattr(
        "app.providers.embeddings.get_embeddings",
        lambda settings: object(),
    )

    monkeypatch.setattr(
        "app.providers.vectorstore.get_vector_store",
        lambda settings, embeddings: FakeVectorStore(),
    )

    monkeypatch.setattr(
        "app.graph.builder.create_graph",
        lambda settings: FakeGraph(),
    )

    get_settings.cache_clear()
    st.cache_resource.clear()

    try:
        app = AppTest.from_file(
            APP_PATH,
            default_timeout=30,
        ).run()

        assert not app.exception

        app.chat_input[0].set_value("Hi").run()

        assert not app.exception

        messages = [item.value for item in app.markdown]

        assert any("Hello from CareConnect AI!" in message for message in messages)
    finally:
        st.cache_resource.clear()
        get_settings.cache_clear()
