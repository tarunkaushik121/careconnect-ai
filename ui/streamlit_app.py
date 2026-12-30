import sys
import time
from pathlib import Path
from app.ingestion.metadata import source_label
# Make the project root importable
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from app.config import get_settings
from app.graph.builder import create_graph
from app.ingestion.pipeline import ingest_documents
from app.providers.embeddings import get_embeddings
from app.providers.vectorstore import get_vector_store

# ------------------------------------------------
# 1. Page configuration
# ------------------------------------------------

st.set_page_config(
    page_title="CareConnect AI",
    page_icon="🏥",
    layout="wide",
)

st.title("🏥 CareConnect AI")
st.caption("Healthcare Knowledge & Intake Support Assistant")
st.info(
    "Demo only: fictional healthcare policies. "
    "Do not enter real patient or member information."
)


# ------------------------------------------------
# 2. Initialize application components
# ------------------------------------------------


@st.cache_resource
def initialize_app():
    settings = get_settings()

    embeddings = get_embeddings(settings)

    vector_store = get_vector_store(
        settings,
        embeddings,
    )

    graph = create_graph(settings)

    return settings, vector_store, graph


try:
    settings, vector_store, graph = initialize_app()
except Exception as error:
    st.error(f"Application initialization failed: {type(error).__name__}")
    st.stop()


# ------------------------------------------------
# 3. Session state
# ------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


def build_history():
    history = []

    for message in st.session_state.messages:
        if message["role"] == "user":
            history.append(HumanMessage(content=message["content"]))
        else:
            history.append(AIMessage(content=message["content"]))

    return history[-10:]


# ------------------------------------------------
# 4. Sidebar - knowledge base
# ------------------------------------------------

with st.sidebar:
    st.header("Knowledge Base")

    if st.button("Process Sample Documents"):
        with st.spinner("Processing healthcare documents..."):
            try:
                count = ingest_documents(
                    settings,
                    vector_store,
                )

                st.success(f"Processed {count} chunks")

            except Exception as error:
                st.error(f"Processing failed: {type(error).__name__}")

    stored = vector_store.get(include=["metadatas"])

    st.metric(
        "Stored Chunks",
        len(stored["ids"]),
    )

    file_names = sorted(
        {
            item.get("source", "unknown")
            for item in stored["metadatas"]
            if item is not None
        }
    )

    st.subheader("Available Documents")

    for name in file_names:
        st.write(f"📄 {name}")

    st.divider()

    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

    with st.expander("Application Settings"):
        st.write(f"LLM: {settings.llm_model}")
        st.write(f"Embedding: {settings.embedding_model}")
        st.write(f"Chunk Size: {settings.chunk_size}")
        st.write(f"Top K: {settings.top_k}")


# ------------------------------------------------
# 5. Display conversation
# ------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant":
            if message.get("route"):
                st.caption(f"Route: {message['route']}")

            if message.get("seconds") is not None:
                st.caption(f"Response time: {message['seconds']:.2f}s")

            documents = message.get("documents", [])

            if documents:
                with st.expander("Retrieved Sources"):
                    for index, document in enumerate(
                        documents,
                        start=1,
                    ):
                        source = document.metadata.get(
                            "source",
                            "unknown",
                        )

                        st.write(f"[{index}] {source}")
                        st.caption(document.page_content[:500])


# ------------------------------------------------
# 6. Chat input and LangGraph execution
# ------------------------------------------------

question = st.chat_input("Ask about healthcare, claims, or member intake...")

if question:
    history = build_history()

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"), st.spinner("Thinking..."):
        try:
            start_time = time.perf_counter()

            result = graph.invoke(
                {
                    "question": question,
                    "history": history,
                }
            )

            elapsed = time.perf_counter() - start_time

            answer = result["answer"]
            documents = result.get("documents", [])

            st.markdown(answer)
            st.caption(f"Route: {result['route']}")
            st.caption(f"Response time: {elapsed:.2f}s")

            if documents:
                with st.expander("Retrieved Sources"):
                    for index, document in enumerate(
                        documents,
                        start=1,
                    ):
                        source = document.metadata.get(
                            "source",
                            "unknown",
                        )

                        st.write(f"[{index}] {source_label(document.metadata)}")
                        st.caption(document.page_content[:500])

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "route": result["route"],
                    "seconds": elapsed,
                    "documents": documents,
                }
            )

        except Exception as error:
            st.error(f"Request failed: {type(error).__name__}")
