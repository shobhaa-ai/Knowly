import json
from pathlib import Path

from src.knowly.generation.service import generate_answer
from src.knowly.retrieval.config import RetrievalConfig


def load_test_cases():
    path = Path("data/evaluation/generation_cases.json")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def evaluate_generation():
    test_cases = load_test_cases()

    config = RetrievalConfig(
        top_k=10,
        max_distance=None,
        rerank_top_k=5,
    )

    passed = 0
    total = len(test_cases)

    for index, case in enumerate(test_cases, start=1):
        question = case["question"]

        result = generate_answer(
            question=question,
            config=config,
        )

        answer = normalize(result.answer)
        expected_terms = [
            normalize(term)
            for term in case["expected_terms"]
        ]

        print(f"\nTest {index}: {question}")
        print("Answer:", result.answer)
        print("Has Context:", result.has_context)
        print("Sources:", len(result.sources))
        print("\nSources:")

        for source in result.sources:
            print(f"\n[{source['source']}]")
            print("Section:", source["section_heading"])
            print("Content:", source["content"])

        if case["should_answer"]:
            success = (
                all(term in answer for term in expected_terms)
                and result.has_context
                and bool(result.sources)
            )

            print("Result:", "PASS" if success else "FAIL")

        else:
            # Absence questions require human review.
            # A non-empty context can contain irrelevant chunks.
            print("Result: MANUAL REVIEW")
            success = None

        if success is True:
            passed += 1

    print("\n--- GENERATION EVALUATION SUMMARY ---")
    print(f"Automated tests passed: {passed}/{total - 1}")
    print("Review the unanswered question manually.")


if __name__ == "__main__":
    evaluate_generation()