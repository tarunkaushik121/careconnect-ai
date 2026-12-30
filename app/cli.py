import sys

from langchain_core.messages import (
    AIMessage,
    HumanMessage,
)
from app.ingestion.metadata import source_label
from app.config import get_settings
from app.graph.builder import create_graph
from app.ingestion.pipeline import ingest_documents
from app.providers.embeddings import get_embeddings
from app.providers.vectorstore import get_vector_store


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m app.cli ingest | ask | chat")
        return

    command = sys.argv[1]
    settings = get_settings()

    if command == "ingest":
        embeddings = get_embeddings(settings)

        vector_store = get_vector_store(
            settings,
            embeddings,
        )

        count = ingest_documents(
            settings,
            vector_store,
        )

        print(f"Stored {count} healthcare chunks")

    elif command == "ask":
        if len(sys.argv) < 3:
            print('Usage: python -m app.cli ask "question"')
            return

        question = " ".join(sys.argv[2:])

        graph = create_graph(settings)

        result = graph.invoke(
            {
                "question": question,
                "history": [],
            }
        )

        print("\nCareConnect AI:")
        print(result["answer"])

    elif command == "chat":
        graph = create_graph(settings)

        history = []

        print("\nWelcome to CareConnect AI")
        print("Type 'exit' to quit.")

        while True:
            question = input("\nYou: ").strip()

            if question.lower() in ("exit", "quit"):
                print("Goodbye!")
                break

            if not question:
                continue

            try:
                result = graph.invoke(
                    {
                        "question": question,
                        "history": history[-10:],
                    }
                )

                answer = result["answer"]

                print("\nCareConnect AI:", answer)
                print("Route:", result["route"])

                history.append(HumanMessage(content=question))

                history.append(AIMessage(content=answer))

            except Exception as error:
                print(
                    "Request failed:",
                    type(error).__name__,
                )

    else:
        print("Unknown command:", command)


if __name__ == "__main__":
    main()
