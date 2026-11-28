from src.knowly.generation.service import generate_answer
from src.knowly.retrieval.config import RetrievalConfig


def main():
    config = RetrievalConfig(
        top_k=10,
        max_distance=0.45,
        rerank_top_k=5,
    )

    question = "What is the company's leave approval process?"

    result = generate_answer(question, config=config)

    print("\nAnswer:")
    print(result.answer)

    print("\nHas Context:")
    print(result.has_context)

    print("\nSources:")
    for source in result.sources:
        print(source)


if __name__ == "__main__":
    main()