import json
from pathlib import Path

from src.knowly.retrieval.config import RetrievalConfig
from src.knowly.retrieval.service import retrieve_context


def load_test_cases():
    path = Path("data/evaluation/retrieval_cases.json")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def evaluate_retrieval():
    test_cases = load_test_cases()

    config = RetrievalConfig(
        top_k=10,
        max_distance=None,
        rerank_top_k=5,
    )

    hits = 0

    for index, test_case in enumerate(test_cases, start=1):
        question = test_case["question"]
        

        chunks = retrieve_context(
            query=question,
            config=config,
        )

        retrieved_content = [
            normalize(chunk.content)
            for chunk in chunks
        ]

        expected_document_id = test_case["expected_document_id"]
        expected_chunk_index = test_case["expected_chunk_index"]

        hit = any(
            chunk.metadata.get("document_id") == expected_document_id
            and chunk.metadata.get("chunk_index") == expected_chunk_index
            for chunk in chunks
        )

        if hit:
            hits += 1

        print(f"\nTest {index}: {question}")
        print("Result:", "PASS" if hit else "FAIL")
        print("Retrieved chunks:", len(chunks))

        if not hit:
            for chunk in chunks:
                print("-", chunk.content)

    total = len(test_cases)
    recall_at_k = hits / total if total else 0

    print("\n--- EVALUATION SUMMARY ---")
    print(f"Passed: {hits}/{total}")
    print(f"Recall@5: {recall_at_k:.2%}")


if __name__ == "__main__":
    evaluate_retrieval()