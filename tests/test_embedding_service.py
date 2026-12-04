from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from knowly.embeddings import service


@pytest.fixture
def mock_db():
    db = MagicMock()
    db.get = AsyncMock()
    db.execute = AsyncMock()
    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    return db


@pytest.fixture
def mock_document():
    return SimpleNamespace(
        id="doc-123",
        status="chunked",
    )


def setup_chunks(mock_db, chunks):
    result = MagicMock()
    result.scalars.return_value.all.return_value = chunks
    mock_db.execute.return_value = result


@pytest.mark.asyncio
async def test_embed_document_success(
    mock_db,
    mock_document,
    monkeypatch,
):
    chunks = [
        SimpleNamespace(id="chunk-1", content="First chunk"),
        SimpleNamespace(id="chunk-2", content="Second chunk"),
    ]

    mock_db.get.return_value = mock_document
    setup_chunks(mock_db, chunks)

    provider = MagicMock()
    provider.embed_documents.return_value = [
        [0.1, 0.2],
        [0.3, 0.4],
    ]

    monkeypatch.setattr(
        service,
        "get_embedding_provider",
        lambda: provider,
    )

    monkeypatch.setattr(
        service,
        "upsert_chunks",
        MagicMock(return_value=2),
    )

    delete_mock = MagicMock()

    monkeypatch.setattr(
        service,
        "delete_stale_document_vectors",
        delete_mock,
    )

    result = await service.embed_document("doc-123", mock_db)

    assert result["total_chunks_embedded"] == 2
    assert mock_document.status == "embedded"

    provider.embed_documents.assert_called_once_with(["First chunk", "Second chunk"])
    delete_mock.assert_called_once()
    mock_db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_embed_document_raises_when_document_missing(
    mock_db,
):
    mock_db.get.return_value = None

    with pytest.raises(ValueError, match="Document not found"):
        await service.embed_document("doc-123", mock_db)

    mock_db.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_embed_document_raises_when_no_chunks_exist(
    mock_db,
    mock_document,
):
    mock_db.get.return_value = mock_document
    setup_chunks(mock_db, [])

    with pytest.raises(ValueError, match="No chunks found"):
        await service.embed_document("doc-123", mock_db)

    mock_db.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_embed_document_rolls_back_on_embedding_failure(
    mock_db,
    mock_document,
    monkeypatch,
):
    chunks = [
        SimpleNamespace(id="chunk-1", content="First chunk"),
    ]

    mock_db.get.return_value = mock_document
    setup_chunks(mock_db, chunks)

    provider = MagicMock()
    provider.embed_documents.side_effect = RuntimeError("Embedding failed")

    monkeypatch.setattr(
        service,
        "get_embedding_provider",
        lambda: provider,
    )

    with pytest.raises(RuntimeError, match="Embedding failed"):
        await service.embed_document("doc-123", mock_db)

    mock_db.rollback.assert_awaited_once()
    mock_db.commit.assert_not_awaited()
