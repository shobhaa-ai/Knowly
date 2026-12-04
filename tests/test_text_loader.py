from langchain_core.documents import Document

from knowly.ingestion.loaders.text_loader import TextLoader


def test_text_loader_extracts_content(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "Knowly is a RAG application.",
        encoding="utf-8",
    )

    loader = TextLoader()
    documents = loader.load(file_path)

    assert len(documents) == 1
    assert isinstance(documents[0], Document)
    assert documents[0].page_content == "Knowly is a RAG application."


def test_text_loader_preserves_metadata(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Sample content", encoding="utf-8")

    documents = TextLoader().load(file_path)

    assert documents[0].metadata == {
        "source": "sample.txt",
        "file_type": "txt",
        "page_number": None,
        "section_heading": None,
    }


def test_text_loader_returns_empty_list_for_empty_file(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("   \n  ", encoding="utf-8")

    documents = TextLoader().load(file_path)

    assert documents == []
