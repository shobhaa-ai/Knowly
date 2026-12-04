from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

import knowly.api.routes.documents as document_routes
from knowly.db.session import get_db
from knowly.main import app


@pytest.fixture
async def api_client():
    db = AsyncMock()

    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client, db

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_upload_document_success(api_client, monkeypatch, tmp_path):
    client, db = api_client

    document = SimpleNamespace(status="processed")
    db.get = AsyncMock(side_effect=[document, document])

    monkeypatch.setattr(document_routes, "TEMP_DIR", tmp_path)

    ingest_mock = AsyncMock(
        return_value={
            "status": "processed",
            "document_id": "doc-123",
            "filename": "sample.txt",
            "file_type": "txt",
            "sections_extracted": 1,
        }
    )
    chunk_mock = AsyncMock()

    async def embed_side_effect(**kwargs):
        document.status = "embedded"

    embed_mock = AsyncMock(side_effect=embed_side_effect)

    monkeypatch.setattr(document_routes, "ingest_file", ingest_mock)
    monkeypatch.setattr(document_routes, "chunk_document", chunk_mock)
    monkeypatch.setattr(document_routes, "embed_document", embed_mock)

    response = await client.post(
        "/api/v1/documents",
        files={"file": ("sample.txt", b"Hello Knowly", "text/plain")},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "embedded"
    assert response.json()["document_id"] == "doc-123"

    ingest_mock.assert_awaited_once()
    chunk_mock.assert_awaited_once()
    embed_mock.assert_awaited_once()


@pytest.mark.asyncio
async def test_upload_document_rejects_unsupported_file(api_client):
    client, _ = api_client

    response = await client.post(
        "/api/v1/documents",
        files={"file": ("sample.docx", b"content")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Unsupported file type. Upload PDF, Markdown, TXT, or HTML."
    )


@pytest.mark.asyncio
async def test_upload_document_rejects_empty_file(
    api_client,
    monkeypatch,
    tmp_path,
):
    client, _ = api_client

    monkeypatch.setattr(document_routes, "TEMP_DIR", tmp_path)

    response = await client.post(
        "/api/v1/documents",
        files={"file": ("empty.txt", b"", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty."


@pytest.mark.asyncio
async def test_get_document_returns_404(api_client, monkeypatch):
    client, _ = api_client

    get_document_mock = AsyncMock(return_value=None)
    monkeypatch.setattr(document_routes, "get_document", get_document_mock)

    response = await client.get("/api/v1/documents/missing-doc")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."
