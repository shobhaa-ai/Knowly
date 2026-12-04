import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from langchain_core.documents import Document

from knowly.ingestion import service


@pytest.fixture
def storage_dirs(tmp_path, monkeypatch):
    raw_dir = tmp_path / "raw"
    processed_dir = tmp_path / "processed"

    monkeypatch.setattr(service, "RAW_DIR", raw_dir)
    monkeypatch.setattr(service, "PROCESSED_DIR", processed_dir)

    return raw_dir, processed_dir


@pytest.fixture
def mock_db():
    db = MagicMock()
    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    return db


@pytest.fixture
def sample_file(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Knowly is a RAG application.", encoding="utf-8")
    return file_path


@pytest.mark.asyncio
async def test_ingest_file_raises_error_when_file_does_not_exist(
    tmp_path,
    mock_db,
):
    file_path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        await service.ingest_file(file_path, mock_db)


@pytest.mark.asyncio
async def test_ingest_file_rejects_unsupported_format(
    tmp_path,
    mock_db,
):
    file_path = tmp_path / "document.docx"
    file_path.write_text("Sample content", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        await service.ingest_file(file_path, mock_db)


@pytest.mark.asyncio
async def test_ingest_file_detects_duplicate(
    sample_file,
    mock_db,
    storage_dirs,
    monkeypatch,
):
    raw_dir, processed_dir = storage_dirs

    existing_document = SimpleNamespace(
        id="existing-document-id",
        filename="sample.txt",
    )

    get_hash_mock = AsyncMock(return_value=existing_document)

    monkeypatch.setattr(
        service,
        "get_document_by_hash",
        get_hash_mock,
    )

    result = await service.ingest_file(sample_file, mock_db)

    assert result == {
        "status": "duplicate",
        "document_id": "existing-document-id",
        "filename": "sample.txt",
    }

    assert not raw_dir.exists()
    assert not processed_dir.exists()

    get_hash_mock.assert_awaited_once()


@pytest.mark.asyncio
async def test_ingest_file_success(sample_file, mock_db, storage_dirs, monkeypatch):
    raw_dir, processed_dir = storage_dirs

    # Mock the document loader
    loader = MagicMock()
    loader.load.return_value = [
        Document(
            page_content="  Knowly is a RAG application.  ",
            metadata={"page": 1},
        )
    ]
    monkeypatch.setattr(
        service.LoaderFactory,
        "get_loader",
        MagicMock(return_value=loader),
    )

    # Mock duplicate lookup
    monkeypatch.setattr(
        service,
        "get_document_by_hash",
        AsyncMock(return_value=None),
    )

    # Mock database document creation
    new_document = SimpleNamespace(
        id="new-document-id",
        filename="sample.txt",
        file_type="txt",
        status="uploaded",
    )
    create_mock = AsyncMock(return_value=new_document)
    monkeypatch.setattr(service, "create_document", create_mock)

    result = await service.ingest_file(sample_file, mock_db)

    # Verify response
    assert result["status"] == "processed"
    assert result["document_id"] == "new-document-id"
    assert result["filename"] == "sample.txt"
    assert result["sections_extracted"] == 1

    # Verify raw file was copied
    raw_files = list(raw_dir.iterdir())
    assert len(raw_files) == 1
    assert raw_files[0].read_text(encoding="utf-8") == ("Knowly is a RAG application.")

    # Verify processed JSON
    processed_file = processed_dir / "new-document-id.json"
    assert processed_file.exists()

    processed_data = json.loads(processed_file.read_text(encoding="utf-8"))

    assert processed_data[0]["page_content"] == ("Knowly is a RAG application.")
    assert processed_data[0]["metadata"]["source"] == "sample.txt"
    assert processed_data[0]["metadata"]["page"] == 1

    # Verify database interactions
    create_mock.assert_awaited_once()
    mock_db.commit.assert_awaited_once()
    mock_db.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_ingest_file_rejects_empty_content(
    sample_file, mock_db, storage_dirs, monkeypatch
):
    raw_dir, processed_dir = storage_dirs

    loader = MagicMock()
    loader.load.return_value = [Document(page_content="   \n  ", metadata={})]

    monkeypatch.setattr(
        service.LoaderFactory,
        "get_loader",
        MagicMock(return_value=loader),
    )

    monkeypatch.setattr(
        service,
        "get_document_by_hash",
        AsyncMock(return_value=None),
    )

    with pytest.raises(ValueError, match="No readable text found"):
        await service.ingest_file(sample_file, mock_db)

    mock_db.rollback.assert_awaited_once()
    mock_db.commit.assert_not_awaited()

    assert list(raw_dir.iterdir()) == []
    assert list(processed_dir.iterdir()) == []


@pytest.mark.asyncio
async def test_ingest_file_cleans_up_when_loader_fails(
    sample_file, mock_db, storage_dirs, monkeypatch
):
    raw_dir, processed_dir = storage_dirs

    loader = MagicMock()
    loader.load.side_effect = RuntimeError("Loader failed")

    monkeypatch.setattr(
        service.LoaderFactory,
        "get_loader",
        MagicMock(return_value=loader),
    )

    monkeypatch.setattr(
        service,
        "get_document_by_hash",
        AsyncMock(return_value=None),
    )

    with pytest.raises(RuntimeError, match="Loader failed"):
        await service.ingest_file(sample_file, mock_db)

    mock_db.rollback.assert_awaited_once()
    mock_db.commit.assert_not_awaited()

    assert list(raw_dir.iterdir()) == []
    assert list(processed_dir.iterdir()) == []


@pytest.mark.asyncio
async def test_ingest_file_cleans_up_when_commit_fails(
    sample_file, mock_db, storage_dirs, monkeypatch
):
    raw_dir, processed_dir = storage_dirs

    loader = MagicMock()
    loader.load.return_value = [
        Document(
            page_content="Knowly is a RAG application.",
            metadata={},
        )
    ]

    monkeypatch.setattr(
        service.LoaderFactory,
        "get_loader",
        MagicMock(return_value=loader),
    )

    monkeypatch.setattr(
        service,
        "get_document_by_hash",
        AsyncMock(return_value=None),
    )

    new_document = SimpleNamespace(
        id="new-document-id",
        filename="sample.txt",
        file_type="txt",
        status="uploaded",
    )

    monkeypatch.setattr(
        service,
        "create_document",
        AsyncMock(return_value=new_document),
    )

    mock_db.commit.side_effect = RuntimeError("Database commit failed")

    with pytest.raises(RuntimeError, match="Database commit failed"):
        await service.ingest_file(sample_file, mock_db)

    mock_db.commit.assert_awaited_once()
    mock_db.rollback.assert_awaited_once()

    assert list(raw_dir.iterdir()) == []
    assert list(processed_dir.iterdir()) == []
