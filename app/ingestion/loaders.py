from langchain_core.documents import Document

from app.config import ROOT


def load_documents() -> list[Document]:
    documents = []

    folder = ROOT / "data" / "sample"

    for file_path in sorted(folder.glob("*.md")):
        content = file_path.read_text(encoding="utf-8")

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": file_path.name,
                },
            )
        )

    if not documents:
        raise ValueError("No healthcare documents found")

    return documents
