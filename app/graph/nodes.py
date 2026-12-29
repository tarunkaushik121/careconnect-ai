from app.generation.generator import (
    chat_reply,
    classify_question,
    generate_answer,
)
from app.graph.state import ChatState


def make_route_node(llm):

    def route(state: ChatState) -> dict:
        result = classify_question(
            llm=llm,
            question=state["question"],
            history=state.get("history"),
        )

        return {"route": result}

    return route


def make_chat_node(llm):

    def chat(state: ChatState) -> dict:
        answer = chat_reply(
            llm=llm,
            question=state["question"],
            history=state.get("history"),
        )

        return {
            "answer": answer,
            "documents": [],
        }

    return chat


def make_retrieve_node(retriever):

    def retrieve(state: ChatState) -> dict:
        documents = retriever.invoke(state["question"])

        return {"documents": documents}

    return retrieve


def make_generate_node(llm):

    def generate(state: ChatState) -> dict:
        answer = generate_answer(
            llm=llm,
            question=state["question"],
            documents=state["documents"],
            history=state.get("history"),
        )

        return {"answer": answer}

    return generate


def pick_route(state: ChatState) -> str:

    if state["route"] == "chat":
        return "chat"

    return "retrieve"
