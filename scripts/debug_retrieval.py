from src.knowly.vectorstore.search import semantic_search
from src.knowly.retrieval.service import retrieve_context
from src.knowly.retrieval.config import RetrievalConfig


def main():
    question = "What is the company's leave approval process?"

    print("\n--- RAW VECTOR SEARCH ---")

    raw_results = semantic_search(
        query=question,
        top_k=10,
    )

    for result in raw_results:
        print("Distance:", result["distance"])
        print("Content:", result["content"])
        print("Metadata:", result["metadata"])
        print("-" * 50)

    print("\n--- FILTERED RETRIEVAL ---")

    config = RetrievalConfig(
        top_k=10,
        max_distance=None,
        rerank_top_k=5,
    )

    chunks = retrieve_context(
        query=question,
        config=config,
    )

    print("Retrieved chunks:", len(chunks))

    for chunk in chunks:
        print("Distance:", chunk.distance)
        print("Content:", chunk.content)
        print("-" * 50)


if __name__ == "__main__":
    main()