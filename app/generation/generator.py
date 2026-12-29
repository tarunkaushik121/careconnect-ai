from typing import Literal

from langchain_core.messages import BaseMessage
from langchain_core.output_parsers import StrOutputParser

from app.generation.prompts import (
    CHAT_PROMPT,
    RAG_PROMPT,
    ROUTER_PROMPT,
    format_context,
)

Route = Literal["chat", "documents"]

HISTORY_LIMIT = 10


def recent_history(
    history: list[BaseMessage] | None,
) -> list[BaseMessage]:
    return (history or [])[-HISTORY_LIMIT:]


def classify_question(
    llm,
    question: str,
    history: list[BaseMessage] | None = None,
) -> Route:
    """Decide whether to chat or retrieve documents."""

    chain = ROUTER_PROMPT | llm | StrOutputParser()

    result = chain.invoke(
        {
            "question": question,
            "history": recent_history(history),
        }
    )

    if result.strip().lower() == "chat":
        return "chat"

    return "documents"


def chat_reply(
    llm,
    question: str,
    history: list[BaseMessage] | None = None,
) -> str:
    """Answer general conversation questions."""

    chain = CHAT_PROMPT | llm | StrOutputParser()

    return chain.invoke(
        {
            "question": question,
            "history": recent_history(history),
        }
    )


def generate_answer(
    llm,
    question: str,
    documents: list,
    history: list[BaseMessage] | None = None,
) -> str:
    """Answer using retrieved healthcare documents."""

    chain = RAG_PROMPT | llm | StrOutputParser()

    return chain.invoke(
        {
            "context": format_context(documents),
            "question": question,
            "history": recent_history(history),
        }
    )
