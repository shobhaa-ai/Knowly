from pathlib import Path

import pytest

from knowly.ingestion.factory import LoaderFactory
from knowly.ingestion.loaders.html_loader import HTMLLoader
from knowly.ingestion.loaders.markdown_loader import MarkdownLoader
from knowly.ingestion.loaders.pdf_loader import PDFLoader
from knowly.ingestion.loaders.text_loader import TextLoader


@pytest.mark.parametrize(
    ("filename", "expected_loader"),
    [
        ("document.pdf", PDFLoader),
        ("document.md", MarkdownLoader),
        ("document.txt", TextLoader),
        ("document.html", HTMLLoader),
        ("document.htm", HTMLLoader),
        ("DOCUMENT.PDF", PDFLoader),
    ],
)
def test_get_loader_returns_correct_loader(filename, expected_loader):
    loader = LoaderFactory.get_loader(Path(filename))

    assert isinstance(loader, expected_loader)


def test_get_loader_rejects_unsupported_extension():
    with pytest.raises(ValueError, match="Unsupported file format"):
        LoaderFactory.get_loader(Path("document.docx"))
