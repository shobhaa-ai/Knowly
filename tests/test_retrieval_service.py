from unittest.mock import MagicMock

import pytest

from knowly.retrieval import service
from knowly.retrieval.config import RetrievalConfig
from knowly.retrieval.schemas import RetrievedChunk


@pytest.fixture
def sample_matches():
    return [
        {
            "content": "Knowly uses vector embeddings.",
            "metadata": {"source": "guide.txt"},
            "distance": 0.2,
        },
        {
            "content": "Knowly supports document search.",
            "metadata": {"source": "docs.txt"},
            "distance": 0.4,
        },
    ]


def test_retrieve_context_filters_and_reranks(
    monkeypatch,
    sample_matches,
):
    semantic_mock = MagicMock(return_value=sample_matches)
    rerank_mock = MagicMock()

    expected_chunks = [
        RetrievedChunk(
            content="Knowly uses vector embeddings.",
            metadata={"source": "guide.txt"},
            distance=0.2,
        )
    ]

    rerank_mock.return_value = expected_chunks

    monkeypatch.setattr(service, "semantic_search", semantic_mock)
    monkeypatch.setattr(service, "rerank_chunks", rerank_mock)

    config = RetrievalConfig(
        top_k=5,
        max_distance=0.3,
        rerank_top_k=2,
    )

    result = service.retrieve_context(
        query="How does Knowly work?",
        config=config,
    )

    assert result == expected_chunks

    semantic_mock.assert_called_once_with(
        query="How does Knowly work?",
        top_k=5,
        where=None,
    )

    rerank_mock.assert_called_once()

    reranked_input = rerank_mock.call_args.kwargs["chunks"]

    assert len(reranked_input) == 1
    assert reranked_input[0].content == ("Knowly uses vector embeddings.")


def test_retrieve_context_returns_empty_when_no_relevant_matches(
    monkeypatch,
):
    monkeypatch.setattr(
        service,
        "semantic_search",
        MagicMock(
            return_value=[
                {
                    "content": "Unrelated content.",
                    "metadata": {},
                    "distance": 0.9,
                }
            ]
        ),
    )

    rerank_mock = MagicMock()

    monkeypatch.setattr(service, "rerank_chunks", rerank_mock)

    config = RetrievalConfig(max_distance=0.3)

    result = service.retrieve_context(
        query="What is Knowly?",
        config=config,
    )

    assert result == []
    rerank_mock.assert_not_called()


def test_retrieve_context_rejects_empty_query():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        service.retrieve_context("   ")


def test_retrieve_context_passes_metadata_filter(
    monkeypatch,
    sample_matches,
):
    semantic_mock = MagicMock(return_value=sample_matches)
    rerank_mock = MagicMock(return_value=[])

    monkeypatch.setattr(service, "semantic_search", semantic_mock)
    monkeypatch.setattr(service, "rerank_chunks", rerank_mock)

    where = {"document_id": "doc-123"}

    service.retrieve_context(
        query="What is Knowly?",
        where=where,
    )

    assert semantic_mock.call_args.kwargs["where"] == where
