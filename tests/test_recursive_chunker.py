from langchain_core.documents import Document

from knowly.chunking.config import ChunkingConfig
from knowly.chunking.strategies.recursive import RecursiveChunker


def test_recursive_chunker_splits_long_text():
    document = Document(
        page_content=(
            "Knowly is a RAG application. "
            "It supports document search. "
            "It uses vector embeddings."
        ),
        metadata={},
    )

    chunker = RecursiveChunker(ChunkingConfig(chunk_size=40, chunk_overlap=0))

    chunks = chunker.chunk([document])

    assert len(chunks) > 1
    assert all(len(chunk.page_content) <= 40 for chunk in chunks)


def test_recursive_chunker_preserves_metadata():
    document = Document(
        page_content="Knowly supports retrieval.",
        metadata={"source": "guide.txt", "page_number": 3},
    )

    chunker = RecursiveChunker(ChunkingConfig())

    chunks = chunker.chunk([document])

    assert chunks[0].metadata["source"] == "guide.txt"
    assert chunks[0].metadata["page_number"] == 3
    assert chunks[0].metadata["chunking_strategy"] == "recursive"


def test_recursive_chunker_records_start_indices():
    document = Document(
        page_content=(
            "First paragraph contains useful information.\n\n"
            "Second paragraph contains more information."
        ),
        metadata={},
    )

    chunker = RecursiveChunker(ChunkingConfig(chunk_size=25, chunk_overlap=0))

    chunks = chunker.chunk([document])

    for chunk in chunks:
        start_index = chunk.metadata["start_index"]

        assert document.page_content[start_index:].startswith(chunk.page_content)


def test_recursive_chunker_handles_multiple_documents():
    documents = [
        Document(page_content="First document.", metadata={"source": "one.txt"}),
        Document(page_content="Second document.", metadata={"source": "two.txt"}),
    ]

    chunker = RecursiveChunker(ChunkingConfig())

    chunks = chunker.chunk(documents)

    assert len(chunks) == 2
    assert chunks[0].metadata["source"] == "one.txt"
    assert chunks[1].metadata["source"] == "two.txt"


def test_recursive_chunker_handles_empty_documents():
    document = Document(page_content="", metadata={})

    chunker = RecursiveChunker(ChunkingConfig())

    chunks = chunker.chunk([document])

    assert chunks == []
