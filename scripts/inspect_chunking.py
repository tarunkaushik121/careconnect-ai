
from app.config import get_settings
from app.ingestion.loaders import load_documents
from app.ingestion.chunker import (
    split_fixed,
    split_recursive,
    split_markdown,
)


def main():
    settings = get_settings()

    documents = load_documents()

    strategies = {
        "fixed": split_fixed,
        "recursive": split_recursive,
        "markdown": split_markdown,
    }

    for name, splitter in strategies.items():
        chunks = splitter(
            documents,
            settings.chunk_size,
            settings.chunk_overlap,
        )

        print(f"\n===== {name.upper()} =====")
        print(f"Total chunks: {len(chunks)}")

        for index, chunk in enumerate(chunks[:3], start=1):
            print(f"\nChunk {index}")
            print(f"Metadata: {chunk.metadata}")
            print(f"Characters: {len(chunk.page_content)}")
            print(chunk.page_content[:300])


if __name__ == "__main__":
    main()
