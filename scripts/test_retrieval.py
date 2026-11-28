from src.knowly.retrieval.config import RetrievalConfig
from src.knowly.retrieval.service import retrieve_context


def main():

    query = input("Enter your question: ")

    config = RetrievalConfig(
        top_k=10,
        max_distance=0.60,
        rerank_top_k=5
    )

    results = retrieve_context(
        query=query,
        config=config,
    )

    if not results:
        print("\nNo relevant context found.")
        return

    print(f"\nRetrieved {len(results)} relevant chunks\n")

    for index, chunk in enumerate(results, start=1):

        print(f"--- Chunk {index} ---")
        print(f"Distance: {chunk.distance:.4f}")
        print(f"Rerank Score: {chunk.rerank_score:.4f}")
        print(f"Metadata: {chunk.metadata}")
        print(f"Content:\n{chunk.content}\n")


if __name__ == "__main__":
    main()