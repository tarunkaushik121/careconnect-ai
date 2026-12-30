
import argparse
import json
from pathlib import Path
from uuid import uuid4

from langchain_chroma import Chroma

from app.config import get_settings
from app.providers.embeddings import get_embeddings
from app.ingestion.loaders import load_path
from app.ingestion.chunker import (
    split_fixed,
    split_recursive,
    split_markdown,
)


STRATEGIES = {
    "fixed": split_fixed,
    "recursive": split_recursive,
    "markdown": split_markdown,
}

DOCUMENT_PATH = Path(
    "data/eval/chunking_benchmark"
)

QUESTIONS_PATH = Path(
    "data/eval/chunking_questions.json"
)


def evaluate_strategy(
    name,
    splitter,
    documents,
    questions,
    embeddings,
    chunk_size,
    chunk_overlap,
    top_k,
):
    # 1. Create chunks using the selected strategy
    chunks = splitter(
        documents,
        chunk_size,
        chunk_overlap,
    )

    if not chunks:
        raise ValueError(
            f"No chunks generated for {name}"
        )

    # 2. Create a separate in-memory Chroma
    # collection for this evaluation run.
    collection_name = (
        f"eval_{name}_{uuid4().hex[:12]}"
    )

    vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
    )

    try:
        # 3. Embed and index the chunks
        vector_store.add_documents(
            documents=chunks,
            ids=[str(i) for i in range(len(chunks))],
        )

        hits = 0
        reciprocal_ranks = []
        details = []

        # 4. Run identical questions
        for item in questions:
            question = item["question"]
            evidence = item["evidence"]

            retrieved = vector_store.similarity_search(
                question,
                k=top_k,
            )

            first_relevant_rank = None

            for rank, chunk in enumerate(
                retrieved,
                start=1,
            ):
                if (
                    evidence.casefold()
                    in chunk.page_content.casefold()
                ):
                    first_relevant_rank = rank
                    break

            # 5. Calculate metrics
            if first_relevant_rank is not None:
                hits += 1
                reciprocal_ranks.append(
                    1 / first_relevant_rank
                )
            else:
                reciprocal_ranks.append(0.0)

            details.append({
                "question": question,
                "rank": first_relevant_rank,
            })

        total = len(questions)

        return {
            "strategy": name,
            "chunks": len(chunks),
            "avg_size": round(
                sum(len(c.page_content) for c in chunks)
                / len(chunks),
                1,
            ),
            "hit_rate": hits / total,
            "mrr": sum(reciprocal_ranks) / total,
            "details": details,
        }

    finally:
        # Remove temporary evaluation data.
        vector_store.delete_collection()


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=180,
    )

    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=30,
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
    )

    args = parser.parse_args()

    if args.chunk_size <= 0:
        parser.error(
            "--chunk-size must be positive"
        )

    if not 0 <= args.chunk_overlap < args.chunk_size:
        parser.error(
            "--chunk-overlap must be >= 0 "
            "and smaller than --chunk-size"
        )

    if args.top_k <= 0:
        parser.error(
            "--top-k must be positive"
        )

    settings = get_settings()

    documents = load_path(DOCUMENT_PATH)

    questions = json.loads(
        QUESTIONS_PATH.read_text(
            encoding="utf-8"
        )
    )

    if not documents or not questions:
        raise ValueError(
            "Benchmark documents and questions "
            "must not be empty"
        )

    embeddings = get_embeddings(settings)

    print(
        f"\nDocuments: {len(documents)}"
        f"\nQuestions: {len(questions)}"
        f"\nChunk size: {args.chunk_size}"
        f"\nOverlap: {args.chunk_overlap}"
        f"\nTop K: {args.top_k}\n"
    )

    results = []

    for name, splitter in STRATEGIES.items():
        print(f"Evaluating {name}...")

        result = evaluate_strategy(
            name=name,
            splitter=splitter,
            documents=documents,
            questions=questions,
            embeddings=embeddings,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap,
            top_k=args.top_k,
        )

        results.append(result)

    print("\n===== EVALUATION RESULTS =====")
    print(
        f"{'Strategy':<12}"
        f"{'Chunks':>8}"
        f"{'Avg chars':>12}"
        f"{'Hit@K':>12}"
        f"{'MRR':>10}"
    )

    for result in results:
        print(
            f"{result['strategy']:<12}"
            f"{result['chunks']:>8}"
            f"{result['avg_size']:>12.1f}"
            f"{result['hit_rate']:>11.1%}"
            f"{result['mrr']:>10.3f}"
        )

    print("\n===== QUESTION DETAILS =====")

    for result in results:
        print(
            f"\nStrategy: {result['strategy']}"
        )

        for item in result["details"]:
            rank = item["rank"]
            status = (
                f"Found at rank {rank}"
                if rank is not None
                else "Not found"
            )

            print(
                f"- {status}: {item['question']}"
            )


if __name__ == "__main__":
    main()
