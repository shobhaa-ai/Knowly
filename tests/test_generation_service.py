from unittest.mock import MagicMock

import pytest

from knowly.generation import service
from knowly.retrieval.schemas import RetrievedChunk


@pytest.fixture
def sample_chunks():
    return [
        RetrievedChunk(
            content="Knowly uses vector embeddings for retrieval.",
            metadata={
                "document_id": "doc-123",
                "chunk_index": 0,
                "section_heading": "Retrieval",
                "page_number": 2,
            },
            distance=0.2,
            rerank_score=0.95,
        )
    ]


def test_generate_answer_returns_grounded_answer_and_sources(
    monkeypatch,
    sample_chunks,
):
    monkeypatch.setattr(
        service,
        "retrieve_context",
        lambda **kwargs: sample_chunks,
    )

    monkeypatch.setattr(
        service,
        "build_context",
        lambda chunks: "Knowly uses vector embeddings.",
    )

    prompt_mock = MagicMock()
    prompt_mock.invoke.return_value = "formatted prompt"

    monkeypatch.setattr(service, "rag_prompt", prompt_mock)

    model = MagicMock()
    model.invoke.return_value.content = "Knowly uses vector embeddings for retrieval."

    monkeypatch.setattr(
        service,
        "get_chat_model",
        lambda: model,
    )

    response = service.generate_answer("How does Knowly retrieve information?")

    assert response.has_context is True
    assert response.answer == ("Knowly uses vector embeddings for retrieval.")

    assert len(response.sources) == 1
    assert response.sources[0]["document_id"] == "doc-123"
    assert response.sources[0]["page_number"] == 2
    assert response.sources[0]["rerank_score"] == 0.95

    model.invoke.assert_called_once_with("formatted prompt")


def test_generate_answer_handles_missing_context(
    monkeypatch,
):
    monkeypatch.setattr(
        service,
        "retrieve_context",
        lambda **kwargs: [],
    )

    model_mock = MagicMock()

    monkeypatch.setattr(
        service,
        "get_chat_model",
        lambda: model_mock,
    )

    response = service.generate_answer("What is Knowly?")

    assert response.has_context is False
    assert response.sources == []
    assert "couldn't find sufficient information" in response.answer

    model_mock.invoke.assert_not_called()


def test_generate_answer_passes_question_and_context_to_prompt(
    monkeypatch,
    sample_chunks,
):
    monkeypatch.setattr(
        service,
        "retrieve_context",
        lambda **kwargs: sample_chunks,
    )

    monkeypatch.setattr(
        service,
        "build_context",
        lambda chunks: "Retrieved context",
    )

    prompt_mock = MagicMock()
    prompt_mock.invoke.return_value = "prompt"

    monkeypatch.setattr(service, "rag_prompt", prompt_mock)

    model = MagicMock()
    model.invoke.return_value.content = "Answer"

    monkeypatch.setattr(
        service,
        "get_chat_model",
        lambda: model,
    )

    question = "What is Knowly?"

    service.generate_answer(question)

    prompt_mock.invoke.assert_called_once_with(
        {
            "context": "Retrieved context",
            "question": question,
        }
    )


def test_generate_answer_propagates_model_failure(
    monkeypatch,
    sample_chunks,
):
    monkeypatch.setattr(
        service,
        "retrieve_context",
        lambda **kwargs: sample_chunks,
    )

    monkeypatch.setattr(
        service,
        "build_context",
        lambda chunks: "Retrieved context",
    )

    prompt_mock = MagicMock()
    prompt_mock.invoke.return_value = "prompt"

    monkeypatch.setattr(service, "rag_prompt", prompt_mock)

    model = MagicMock()
    model.invoke.side_effect = RuntimeError("Groq API unavailable")

    monkeypatch.setattr(
        service,
        "get_chat_model",
        lambda: model,
    )

    with pytest.raises(RuntimeError, match="Groq API unavailable"):
        service.generate_answer("What is Knowly?")
