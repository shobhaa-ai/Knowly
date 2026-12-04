from unittest.mock import MagicMock

import pytest

from knowly.ingestion.loaders.pdf_loader import PDFLoader


def test_pdf_loader_extracts_pages(tmp_path, monkeypatch):
    file_path = tmp_path / "guide.pdf"
    file_path.write_bytes(b"%PDF-1.4")

    page1 = MagicMock()
    page1.extract_text.return_value = "Introduction to Knowly."

    page2 = MagicMock()
    page2.extract_text.return_value = "Knowly supports RAG."

    reader = MagicMock()
    reader.pages = [page1, page2]

    monkeypatch.setattr(
        "knowly.ingestion.loaders.pdf_loader.PdfReader",
        MagicMock(return_value=reader),
    )

    documents = PDFLoader().load(file_path)

    assert len(documents) == 2
    assert documents[0].page_content == "Introduction to Knowly."
    assert documents[1].page_content == "Knowly supports RAG."


def test_pdf_loader_preserves_page_metadata(tmp_path, monkeypatch):
    file_path = tmp_path / "guide.pdf"
    file_path.write_bytes(b"%PDF-1.4")

    page = MagicMock()
    page.extract_text.return_value = "Sample content."

    reader = MagicMock()
    reader.pages = [page]

    monkeypatch.setattr(
        "knowly.ingestion.loaders.pdf_loader.PdfReader",
        MagicMock(return_value=reader),
    )

    documents = PDFLoader().load(file_path)

    assert documents[0].metadata == {
        "source": "guide.pdf",
        "file_type": "pdf",
        "page_number": 1,
        "section_heading": None,
    }


def test_pdf_loader_skips_empty_pages(tmp_path, monkeypatch):
    file_path = tmp_path / "guide.pdf"
    file_path.write_bytes(b"%PDF-1.4")

    page1 = MagicMock()
    page1.extract_text.return_value = "Useful content."

    page2 = MagicMock()
    page2.extract_text.return_value = ""

    page3 = MagicMock()
    page3.extract_text.return_value = None

    reader = MagicMock()
    reader.pages = [page1, page2, page3]

    monkeypatch.setattr(
        "knowly.ingestion.loaders.pdf_loader.PdfReader",
        MagicMock(return_value=reader),
    )

    documents = PDFLoader().load(file_path)

    assert len(documents) == 1
    assert documents[0].page_content == "Useful content."
    assert documents[0].metadata["page_number"] == 1


def test_pdf_loader_falls_back_to_text(tmp_path):
    file_path = tmp_path / "notes.pdf"
    file_path.write_text(
        "This is actually a text file.",
        encoding="utf-8",
    )

    documents = PDFLoader().load(file_path)

    assert len(documents) == 1
    assert documents[0].page_content == "This is actually a text file."
    assert documents[0].metadata["file_type"] == "txt"
    assert documents[0].metadata["page_number"] == 1


def test_pdf_loader_returns_empty_for_blank_text_fallback(tmp_path):
    file_path = tmp_path / "empty.pdf"
    file_path.write_text("   \n  ", encoding="utf-8")

    documents = PDFLoader().load(file_path)

    assert documents == []


def test_pdf_loader_propagates_malformed_pdf_error(tmp_path, monkeypatch):
    file_path = tmp_path / "broken.pdf"
    file_path.write_bytes(b"%PDF-1.4")

    monkeypatch.setattr(
        "knowly.ingestion.loaders.pdf_loader.PdfReader",
        MagicMock(side_effect=ValueError("Malformed PDF")),
    )

    with pytest.raises(ValueError, match="Malformed PDF"):
        PDFLoader().load(file_path)
