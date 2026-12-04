from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from knowly.vectorstore import repository


@pytest.fixture
def mock_collection(monkeypatch):
    collection = MagicMock()

    monkeypatch.setattr(
        repository,
        "get_chunks_collection",
        lambda: collection,
    )

    return collection


def test_upsert_chunks_stores_embeddings_and_metadata(
    mock_collection,
):
    chunks = [
        SimpleNamespace(
            id="chunk-1",
            content="Knowly is a RAG application.",
            document_id="doc-1",
            chunk_index=0,
            chunking_strategy="recursive",
            char_count=28,
            content_hash="hash-1",
            section_heading="Introduction",
            page_number=1,
        )
    ]

    embeddings = [[0.1, 0.2, 0.3]]

    result = repository.upsert_chunks(chunks, embeddings)

    assert result == 1

    mock_collection.upsert.assert_called_once_with(
        ids=["chunk-1"],
        embeddings=embeddings,
        documents=["Knowly is a RAG application."],
        metadatas=[
            {
                "document_id": "doc-1",
                "chunk_index": 0,
                "chunking_strategy": "recursive",
                "char_count": 28,
                "content_hash": "hash-1",
                "section_heading": "Introduction",
                "page_number": 1,
            }
        ],
    )


def test_delete_stale_document_vectors(
    mock_collection,
):
    mock_collection.get.return_value = {"ids": ["chunk-1", "chunk-2", "chunk-old"]}

    deleted = repository.delete_stale_document_vectors(
        document_id="doc-1",
        current_chunk_ids=["chunk-1", "chunk-2"],
    )

    assert deleted == 1

    mock_collection.delete.assert_called_once_with(ids=["chunk-old"])


def test_delete_document_vectors(
    mock_collection,
):
    mock_collection.get.return_value = {"ids": ["chunk-1", "chunk-2"]}

    deleted = repository.delete_document_vectors("doc-1")

    assert deleted == 2

    mock_collection.delete.assert_called_once_with(ids=["chunk-1", "chunk-2"])
