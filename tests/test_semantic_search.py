from unittest.mock import MagicMock

import pytest

from knowly.vectorstore import search


@pytest.fixture
def mock_search_dependencies(monkeypatch):
    provider = MagicMock()
    provider.embed_query.return_value = [0.1, 0.2, 0.3]

    collection = MagicMock()

    monkeypatch.setattr(
        search,
        "get_embedding_provider",
        lambda: provider,
    )

    monkeypatch.setattr(
        search,
        "get_chunks_collection",
        lambda: collection,
    )

    return provider, collection


def test_semantic_search_returns_formatted_matches(
    mock_search_dependencies,
):
    provider, collection = mock_search_dependencies

    collection.query.return_value = {
        "documents": [["Knowly uses RAG."]],
        "metadatas": [[{"source": "guide.txt"}]],
        "distances": [[0.2]],
    }

    results = search.semantic_search(
        query="What is Knowly?",
        top_k=3,
    )

    assert results == [
        {
            "content": "Knowly uses RAG.",
            "metadata": {"source": "guide.txt"},
            "distance": 0.2,
        }
    ]

    provider.embed_query.assert_called_once_with("What is Knowly?")

    collection.query.assert_called_once_with(
        query_embeddings=[[0.1, 0.2, 0.3]],
        n_results=3,
        include=["documents", "metadatas", "distances"],
    )


def test_semantic_search_passes_metadata_filter(
    mock_search_dependencies,
):
    _, collection = mock_search_dependencies

    collection.query.return_value = {
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]],
    }

    where = {"document_id": "doc-123"}

    results = search.semantic_search(
        query="What is Knowly?",
        where=where,
    )

    assert results == []

    assert collection.query.call_args.kwargs["where"] == where


def test_semantic_search_rejects_invalid_input():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        search.semantic_search("   ")

    with pytest.raises(ValueError, match="top_k must be greater than zero"):
        search.semantic_search("What is Knowly?", top_k=0)
