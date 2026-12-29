from typing import Literal, TypedDict

from langchain_core.documents import Document
from langchain_core.messages import BaseMessage


class ChatState(TypedDict, total=False):
    question: str
    history: list[BaseMessage]
    route: Literal["chat", "documents"]
    documents: list[Document]
    answer: str
