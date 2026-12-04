from pathlib import Path

from knowly.ingestion.base import BaseDocumentLoader
from knowly.ingestion.loaders.html_loader import HTMLLoader
from knowly.ingestion.loaders.markdown_loader import MarkdownLoader
from knowly.ingestion.loaders.pdf_loader import PDFLoader
from knowly.ingestion.loaders.text_loader import TextLoader


class LoaderFactory:
    _loaders = {
        ".pdf": PDFLoader,
        ".md": MarkdownLoader,
        ".txt": TextLoader,
        ".html": HTMLLoader,
        ".htm": HTMLLoader,
    }

    @classmethod
    def get_loader(
        cls,
        file_path: Path,
    ) -> BaseDocumentLoader:

        extension = file_path.suffix.lower()

        loader_class = cls._loaders.get(extension)

        if loader_class is None:
            raise ValueError(f"Unsupported file format: {extension}")

        return loader_class()
