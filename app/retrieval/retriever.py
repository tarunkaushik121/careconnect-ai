from app.config import Settings


def get_retriever(settings: Settings, vector_store):
    return vector_store.as_retriever(
        search_kwargs={
            "k": settings.top_k,
        }
    )
