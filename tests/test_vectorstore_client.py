from unittest.mock import MagicMock

from knowly.vectorstore import client


def test_get_chroma_client_creates_directory_and_client(
    tmp_path,
    monkeypatch,
):
    chroma_dir = tmp_path / "chroma"

    monkeypatch.setattr(client, "CHROMA_DIR", chroma_dir)

    persistent_client = MagicMock()
    persistent_client_class = MagicMock(return_value=persistent_client)

    monkeypatch.setattr(
        client.chromadb,
        "PersistentClient",
        persistent_client_class,
    )

    result = client.get_chroma_client()

    assert chroma_dir.exists()
    assert result is persistent_client

    persistent_client_class.assert_called_once_with(path=str(chroma_dir))


def test_get_chunks_collection_uses_correct_configuration(
    monkeypatch,
):
    mock_chroma_client = MagicMock()
    expected_collection = MagicMock()

    mock_chroma_client.get_or_create_collection.return_value = expected_collection

    monkeypatch.setattr(
        client,
        "get_chroma_client",
        lambda: mock_chroma_client,
    )

    result = client.get_chunks_collection()

    assert result is expected_collection

    mock_chroma_client.get_or_create_collection.assert_called_once_with(
        name="knowly_chunks",
        metadata={"hnsw:space": "cosine"},
    )
