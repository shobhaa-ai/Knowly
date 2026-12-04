from langchain_core.documents import Document

from knowly.chunking.config import ChunkingConfig
from knowly.chunking.strategies.fixed import FixedSizeChunker


def test_fixed_chunker_splits_text_into_chunks():
    document = Document(
        page_content="ABCDEFGHIJ",
        metadata={"source": "sample.txt"},
    )

    chunker = FixedSizeChunker(ChunkingConfig(chunk_size=4, chunk_overlap=0))

    chunks = chunker.chunk([document])

    assert [chunk.page_content for chunk in chunks] == [
        "ABCD",
        "EFGH",
        "IJ",
    ]


def test_fixed_chunker_applies_overlap():
    document = Document(
        page_content="ABCDEFGHIJ",
        metadata={},
    )

    chunker = FixedSizeChunker(ChunkingConfig(chunk_size=5, chunk_overlap=2))

    chunks = chunker.chunk([document])

    assert [chunk.page_content for chunk in chunks] == [
        "ABCDE",
        "DEFGH",
        "GHIJ",
    ]


def test_fixed_chunker_preserves_metadata():
    document = Document(
        page_content="ABCDEFGHIJ",
        metadata={"source": "sample.txt", "page_number": 2},
    )

    chunker = FixedSizeChunker(ChunkingConfig(chunk_size=5, chunk_overlap=0))

    chunks = chunker.chunk([document])

    assert chunks[0].metadata["source"] == "sample.txt"
    assert chunks[0].metadata["page_number"] == 2
    assert chunks[0].metadata["chunking_strategy"] == "fixed"


def test_fixed_chunker_records_start_indices():
    document = Document(
        page_content="ABCDEFGHIJ",
        metadata={},
    )

    chunker = FixedSizeChunker(ChunkingConfig(chunk_size=5, chunk_overlap=2))

    chunks = chunker.chunk([document])

    assert [chunk.metadata["start_index"] for chunk in chunks] == [
        0,
        3,
        6,
    ]


def test_fixed_chunker_handles_empty_documents():
    document = Document(page_content="", metadata={})

    chunker = FixedSizeChunker(ChunkingConfig())

    assert chunker.chunk([document]) == []


def test_fixed_chunker_does_not_mutate_original_metadata():
    original_metadata = {"source": "sample.txt"}

    document = Document(
        page_content="ABCDEFGHIJ",
        metadata=original_metadata,
    )

    chunker = FixedSizeChunker(ChunkingConfig(chunk_size=5, chunk_overlap=0))

    chunks = chunker.chunk([document])

    assert "chunking_strategy" not in document.metadata
    assert "start_index" not in document.metadata
    assert chunks[0].metadata is not document.metadata
