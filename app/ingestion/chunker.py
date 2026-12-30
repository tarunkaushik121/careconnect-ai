
from collections.abc import Callable

from langchain_core.documents import Document
from langchain_text_splitters import (
    CharacterTextSplitter,
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from app.config import Settings


HEADINGS = [
    ("#", "h1"),
    ("##", "h2"),
    ("###", "h3"),
]


# Strategy 1: Fixed-size chunking
def split_fixed(
    documents: list[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Document]:

    splitter = CharacterTextSplitter(
        separator="",
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
    )

    return splitter.split_documents(documents)


# Strategy 2: Recursive chunking
def split_recursive(
    documents: list[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Document]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        add_start_index=True,
    )

    return splitter.split_documents(documents)


# Strategy 3: Markdown section-aware chunking
def split_markdown(
    documents: list[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> list[Document]:

    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=HEADINGS,
        strip_headers=False,
    )

    sections = []

    for document in documents:

        markdown_sections = markdown_splitter.split_text(
            document.page_content
        )

        for section in markdown_sections:

            metadata = {
                **document.metadata,
                **section.metadata,
            }

            heading_names = [
                section.metadata[key]
                for _, key in HEADINGS
                if key in section.metadata
            ]

            if heading_names:
                metadata["section"] = " > ".join(
                    heading_names
                )

            sections.append(
                Document(
                    page_content=section.page_content,
                    metadata=metadata,
                )
            )

    return split_recursive(
        sections,
        chunk_size,
        chunk_overlap,
    )


# Strategy registry
STRATEGIES: dict[
    str,
    Callable[[list[Document], int, int], list[Document]],
] = {
    "fixed": split_fixed,
    "recursive": split_recursive,
    "markdown": split_markdown,
}


def split_documents(
    documents: list[Document],
    settings: Settings,
) -> list[Document]:

    strategy = settings.chunk_strategy

    if strategy not in STRATEGIES:
        raise ValueError(
            f"Unknown chunk strategy: {strategy}. "
            f"Choose from: {sorted(STRATEGIES)}"
        )

    splitter = STRATEGIES[strategy]

    return splitter(
        documents,
        settings.chunk_size,
        settings.chunk_overlap,
    )
