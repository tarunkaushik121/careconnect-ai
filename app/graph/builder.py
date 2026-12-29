from langgraph.graph import (
    END,
    START,
    StateGraph,
)

from app.config import Settings
from app.graph.nodes import (
    make_chat_node,
    make_generate_node,
    make_retrieve_node,
    make_route_node,
    pick_route,
)
from app.graph.state import ChatState
from app.providers.embeddings import get_embeddings
from app.providers.llm import get_llm
from app.providers.vectorstore import get_vector_store
from app.retrieval.retriever import get_retriever


def build_graph(llm, retriever):

    graph = StateGraph(ChatState)

    graph.add_node(
        "route",
        make_route_node(llm),
    )

    graph.add_node(
        "chat",
        make_chat_node(llm),
    )

    graph.add_node(
        "retrieve",
        make_retrieve_node(retriever),
    )

    graph.add_node(
        "generate",
        make_generate_node(llm),
    )

    graph.add_edge(START, "route")

    graph.add_conditional_edges(
        "route",
        pick_route,
        ["chat", "retrieve"],
    )

    graph.add_edge("chat", END)

    graph.add_edge("retrieve", "generate")

    graph.add_edge("generate", END)

    return graph.compile()


def create_graph(settings: Settings):

    llm = get_llm(settings)

    embeddings = get_embeddings(settings)

    vector_store = get_vector_store(
        settings,
        embeddings,
    )

    retriever = get_retriever(
        settings,
        vector_store,
    )

    return build_graph(llm, retriever)
