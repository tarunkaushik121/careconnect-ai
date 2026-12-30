import hashlib
from datetime import date
from app.config import Settings
from app.ingestion.chunker import split_documents
from app.ingestion.loaders import load_documents


def ingest_documents(settings: Settings, vector_store) -> int:
    documents = load_documents()

    chunks = split_documents(documents, settings)
    today = date.today().isoformat()

    for chunk in chunks:
        chunk.metadata["ingested_at"] = today

    chunk_ids = []

    for index, chunk in enumerate(chunks):
        identifier = f"{chunk.metadata['source']}:{index}:{chunk.page_content}"

        chunk_id = hashlib.sha256(identifier.encode("utf-8")).hexdigest()

        chunk_ids.append(chunk_id)

    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids,
    )

    return len(chunks)
