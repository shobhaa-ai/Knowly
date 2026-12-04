from unittest.mock import MagicMock

import pytest

from knowly.retrieval import reranker
from knowly.retrieval.schemas import RetrievedChunk


@pytest.fixture
def sample_chunks():
    return [
        RetrievedChunk(
            content="Knowly uses vector embeddings.",
            metadata={"source": "guide.txt"},
            distance=0.3,
        ),
        RetrievedChunk(
            content="Knowly has a dashboard.",
            metadata={"source": "dashboard.txt"},
            distance=0.2,
        ),
        RetrievedChunk(
            content="Knowly supports document retrieval.",
            metadata={"source": "docs.txt"},
            distance=0.4,
        ),
    ]


def test_rerank_chunks_sorts_by_score(
    monkeypatch,
    sample_chunks,
):
    mock_model = MagicMock()
    mock_model.predict.return_value = [0.4, 0.9, 0.7]

    monkeypatch.setattr(
        reranker,
        "get_reranker",
        lambda: mock_model,
    )

    results = reranker.rerank_chunks(
        query="How does Knowly work?",
        chunks=sample_chunks,
    )

    assert [chunk.content for chunk in results] == [
        "Knowly has a dashboard.",
        "Knowly supports document retrieval.",
        "Knowly uses vector embeddings.",
    ]

    assert [chunk.rerank_score for chunk in results] == [
        0.9,
        0.7,
        0.4,
    ]


def test_rerank_chunks_respects_top_k(
    monkeypatch,
    sample_chunks,
):
    mock_model = MagicMock()
    mock_model.predict.return_value = [0.4, 0.9, 0.7]

    monkeypatch.setattr(
        reranker,
        "get_reranker",
        lambda: mock_model,
    )

    results = reranker.rerank_chunks(
        query="How does Knowly work?",
        chunks=sample_chunks,
        top_k=2,
    )

    assert len(results) == 2
    assert results[0].rerank_score == 0.9


def test_rerank_chunks_handles_empty_input():
    results = reranker.rerank_chunks(
        query="How does Knowly work?",
        chunks=[],
    )

    assert results == []
