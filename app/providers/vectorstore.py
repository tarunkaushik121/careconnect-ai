from langchain_chroma import Chroma

from app.config import ROOT, Settings


def get_vector_store(settings: Settings, embeddings) -> Chroma:
    database_path = ROOT / settings.chroma_path

    database_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    return Chroma(
        collection_name=settings.collection_name,
        embedding_function=embeddings,
        persist_directory=str(database_path),
    )
