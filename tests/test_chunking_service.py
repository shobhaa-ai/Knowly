import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from langchain_core.documents import Document

from knowly.chunking import service


@pytest.fixture
def mock_db():
    db = MagicMock()
    db.get = AsyncMock()
    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    return db


@pytest.fixture
def storage_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "PROCESSED_DIR", tmp_path)
    return tmp_path


@pytest.fixture
def sample_document_file(storage_dir):
    file_path = storage_dir / "doc-123.json"

    file_path.write_text(
        json.dumps(
            [
                {
                    "page_content": "Knowly is a RAG application.",
                    "metadata": {"source": "guide.txt"},
                }
            ]
        ),
        encoding="utf-8",
    )

    return file_path


@pytest.fixture
def mock_document():
    return SimpleNamespace(
        id="doc-123",
        status="processed",
    )


def test_chunk_document_raises_when_document_not_found(
    mock_db,
):
    mock_db.get.return_value = None

    with pytest.raises(ValueError, match="Document not found"):
        import asyncio

        asyncio.run(service.chunk_document("doc-123", mock_db))

    mock_db.rollback.assert_not_awaited()


def test_chunk_document_raises_when_processed_file_missing(
    mock_db,
    mock_document,
    storage_dir,
):
    import asyncio

    mock_db.get.return_value = mock_document

    with pytest.raises(FileNotFoundError, match="Processed file not found"):
        asyncio.run(service.chunk_document("doc-123", mock_db))

    mock_db.rollback.assert_not_awaited()


def test_chunk_document_rejects_empty_extracted_content(
    mock_db,
    mock_document,
    storage_dir,
):
    import asyncio

    mock_db.get.return_value = mock_document

    (storage_dir / "doc-123.json").write_text(
        "[]",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="No extracted content"):
        asyncio.run(service.chunk_document("doc-123", mock_db))

    mock_db.rollback.assert_awaited_once()


def test_chunk_document_success(
    mock_db,
    mock_document,
    sample_document_file,
    monkeypatch,
):
    import asyncio

    mock_db.get.return_value = mock_document

    expected_chunks = [
        Document(
            page_content="Knowly is a RAG application.",
            metadata={"source": "guide.txt"},
        )
    ]

    fake_chunker = MagicMock()
    fake_chunker.chunk.return_value = expected_chunks

    factory_mock = MagicMock(return_value=fake_chunker)

    monkeypatch.setattr(
        service.ChunkerFactory,
        "get_chunker",
        factory_mock,
    )

    replace_mock = AsyncMock(return_value=1)

    monkeypatch.setattr(
        service,
        "replace_document_chunks",
        replace_mock,
    )

    result = asyncio.run(service.chunk_document("doc-123", mock_db))

    assert result == {
        "status": "success",
        "document_id": "doc-123",
        "strategy": "recursive",
        "total_chunks": 1,
    }

    assert mock_document.status == "chunked"
    mock_db.commit.assert_awaited_once()
    mock_db.rollback.assert_not_awaited()
    replace_mock.assert_awaited_once()


def test_chunk_document_rejects_empty_chunking_result(
    mock_db,
    mock_document,
    sample_document_file,
    monkeypatch,
):
    import asyncio

    mock_db.get.return_value = mock_document

    fake_chunker = MagicMock()
    fake_chunker.chunk.return_value = []

    monkeypatch.setattr(
        service.ChunkerFactory,
        "get_chunker",
        MagicMock(return_value=fake_chunker),
    )

    with pytest.raises(ValueError, match="Chunking produced no results"):
        asyncio.run(service.chunk_document("doc-123", mock_db))

    mock_db.rollback.assert_awaited_once()
    mock_db.commit.assert_not_awaited()


def test_chunk_document_rolls_back_when_strategy_is_invalid(
    mock_db,
    mock_document,
    sample_document_file,
    monkeypatch,
):
    import asyncio

    mock_db.get.return_value = mock_document

    monkeypatch.setattr(
        service.ChunkerFactory,
        "get_chunker",
        MagicMock(side_effect=ValueError("Unsupported strategy")),
    )

    with pytest.raises(ValueError, match="Unsupported strategy"):
        asyncio.run(service.chunk_document("doc-123", mock_db))

    mock_db.rollback.assert_awaited_once()


def test_chunk_document_rolls_back_when_saving_chunks_fails(
    mock_db,
    mock_document,
    sample_document_file,
    monkeypatch,
):
    import asyncio

    mock_db.get.return_value = mock_document

    fake_chunker = MagicMock()
    fake_chunker.chunk.return_value = [Document(page_content="A chunk", metadata={})]

    monkeypatch.setattr(
        service.ChunkerFactory,
        "get_chunker",
        MagicMock(return_value=fake_chunker),
    )

    monkeypatch.setattr(
        service,
        "replace_document_chunks",
        AsyncMock(side_effect=RuntimeError("Database error")),
    )

    with pytest.raises(RuntimeError, match="Database error"):
        asyncio.run(service.chunk_document("doc-123", mock_db))

    mock_db.rollback.assert_awaited_once()
    mock_db.commit.assert_not_awaited()


def test_chunk_document_rolls_back_on_invalid_json(
    mock_db,
    mock_document,
    storage_dir,
):
    import asyncio

    mock_db.get.return_value = mock_document

    (storage_dir / "doc-123.json").write_text(
        "{invalid json",
        encoding="utf-8",
    )

    with pytest.raises(json.JSONDecodeError):
        asyncio.run(service.chunk_document("doc-123", mock_db))

    mock_db.rollback.assert_awaited_once()
