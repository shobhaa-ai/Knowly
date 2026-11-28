from src.knowly.retrieval.config import RetrievalConfig
from src.knowly.retrieval.service import retrieve_context
from src.knowly.retrieval.context_builder import build_context


def main():

    query = input("Enter your question: ")

    config = RetrievalConfig(
        top_k=10,
        max_distance=None,
        rerank_top_k=5,
    )

    chunks = retrieve_context(
        query=query,
        config=config,
    )

    context = build_context(chunks)

    if not context:
        print("\nNo relevant context found.")
        return

    print("\n========== RETRIEVED CONTEXT ==========\n")
    print(context)


if __name__ == "__main__":
    main()