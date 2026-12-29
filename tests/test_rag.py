import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import HumanMessage
from langchain_core.vectorstores import InMemoryVectorStore

from app.generation.generator import (
    classify_question,
    recent_history,
)
from app.generation.prompts import format_context
from app.graph.builder import build_graph
from app.ingestion.chunker import split_documents
from app.ingestion.loaders import load_documents
from app.ingestion.pipeline import ingest_documents
from app.providers.vectorstore import get_vector_store
from app.retrieval.retriever import get_retriever

SAMPLE_DOCS = [
    Document(
        page_content=(
            "Member intake involves receiving requests, "
            "validating required fields and processing updates."
        ),
        metadata={"source": "member_intake.md"},
    ),
    Document(
        page_content=(
            "Retryable intake failures include temporary "
            "network errors and downstream service timeouts."
        ),
        metadata={"source": "intake_exception_handling.md"},
    ),
]


@pytest.fixture
def fake_embeddings():
    return DeterministicFakeEmbedding(size=32)


@pytest.fixture
def fake_retriever(fake_embeddings, settings):
    store = InMemoryVectorStore.from_documents(
        SAMPLE_DOCS,
        fake_embeddings,
    )

    return get_retriever(settings, store)


# --------------------------------------
# Document loading
# --------------------------------------


def test_load_healthcare_documents():
    documents = load_documents()

    assert len(documents) > 0

    assert all("source" in document.metadata for document in documents)


# --------------------------------------
# Chunking
# --------------------------------------


def test_chunking_preserves_metadata(settings):
    chunks = split_documents(
        SAMPLE_DOCS,
        settings,
    )

    assert len(chunks) > 0

    assert all(len(chunk.page_content) <= settings.chunk_size for chunk in chunks)

    assert all("source" in chunk.metadata for chunk in chunks)


# --------------------------------------
# RAG context formatting
# --------------------------------------


def test_context_includes_source():
    context = format_context(SAMPLE_DOCS)

    assert "[1]" in context
    assert "[2]" in context
    assert "member_intake.md" in context


# --------------------------------------
# Router behavior
# --------------------------------------


@pytest.mark.parametrize(
    "response, expected",
    [
        ("chat", "chat"),
        ("documents", "documents"),
        ("unknown", "documents"),
    ],
)
def test_router_classification(response, expected):
    llm = FakeListChatModel(responses=[response])

    route = classify_question(
        llm=llm,
        question="What is intake?",
    )

    assert route == expected


# --------------------------------------
# Conversation history
# --------------------------------------


def test_history_limit():
    history = [HumanMessage(content=str(i)) for i in range(20)]

    result = recent_history(history)

    assert len(result) == 10
    assert result[-1].content == "19"


# --------------------------------------
# Document route
# --------------------------------------


def test_document_question_uses_rag(fake_retriever):
    fake_llm = FakeListChatModel(
        responses=[
            "documents",
            "Member intake validates requests [1].",
        ]
    )

    graph = build_graph(
        fake_llm,
        fake_retriever,
    )

    result = graph.invoke(
        {
            "question": "What is member intake?",
            "history": [],
        }
    )

    assert result["route"] == "documents"
    assert "Member intake" in result["answer"]
    assert len(result["documents"]) > 0


# --------------------------------------
# General chat route
# --------------------------------------


def test_general_question_skips_retrieval(fake_retriever):
    fake_llm = FakeListChatModel(
        responses=[
            "chat",
            "Hello! How can I help?",
        ]
    )

    graph = build_graph(
        fake_llm,
        fake_retriever,
    )

    result = graph.invoke(
        {
            "question": "Hi!",
            "history": [],
        }
    )

    assert result["route"] == "chat"
    assert result["answer"] == "Hello! How can I help?"
    assert result["documents"] == []


# --------------------------------------
# Persistent ingestion
# --------------------------------------


def test_reingestion_does_not_duplicate(
    tmp_path,
    settings,
    fake_embeddings,
):
    settings.chroma_path = str(tmp_path / "chroma")
    settings.collection_name = "test_intake"

    store = get_vector_store(
        settings,
        fake_embeddings,
    )

    first_count = ingest_documents(settings, store)
    first_ids = store.get()["ids"]

    second_count = ingest_documents(settings, store)
    second_ids = store.get()["ids"]

    assert first_count == second_count
    assert len(first_ids) == len(second_ids)
