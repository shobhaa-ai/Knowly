import numpy as np
from langchain_core.documents import Document

from knowly.chunking.config import ChunkingConfig
from knowly.chunking.strategies import semantic


class FakeEmbeddingProvider:
    def __init__(self, embeddings):
        self.embeddings = embeddings
        self.call_count = 0

    def embed_documents(self, texts):
        self.call_count += 1
        assert len(texts) == len(self.embeddings)
        return self.embeddings


def create_chunker(monkeypatch, embeddings, config=None):
    provider = FakeEmbeddingProvider(embeddings)

    monkeypatch.setattr(
        semantic,
        "SentenceTransformerProvider",
        lambda: provider,
    )

    chunker = semantic.SemanticChunker(config or ChunkingConfig())

    return chunker, provider


def test_split_sentences_extracts_sentences():
    text = "First sentence. Second sentence! Third sentence?"

    sentences = semantic.split_sentences(text)

    assert sentences == [
        "First sentence.",
        "Second sentence!",
        "Third sentence?",
    ]


def test_semantic_chunker_splits_on_low_similarity(monkeypatch):
    document = Document(
        page_content=("Cats are animals. Dogs are friendly. Dogs enjoy playing."),
        metadata={"source": "animals.txt"},
    )

    embeddings = [
        np.array([1.0, 0.0]),
        np.array([0.0, 1.0]),
        np.array([0.0, 1.0]),
    ]

    chunker, provider = create_chunker(
        monkeypatch,
        embeddings,
        ChunkingConfig(
            chunk_size=500,
            similarity_threshold=0.55,
        ),
    )

    chunks = chunker.chunk([document])

    assert len(chunks) == 2
    assert chunks[0].page_content == "Cats are animals."
    assert chunks[1].page_content == ("Dogs are friendly. Dogs enjoy playing.")
    assert provider.call_count == 1


def test_semantic_chunker_keeps_similar_sentences_together(monkeypatch):
    document = Document(
        page_content="First sentence. Second sentence.",
        metadata={},
    )

    embeddings = [
        np.array([1.0, 0.0]),
        np.array([1.0, 0.0]),
    ]

    chunker, _ = create_chunker(
        monkeypatch,
        embeddings,
        ChunkingConfig(
            chunk_size=500,
            similarity_threshold=0.55,
        ),
    )

    chunks = chunker.chunk([document])

    assert len(chunks) == 1
    assert chunks[0].page_content == ("First sentence. Second sentence.")


def test_semantic_chunker_respects_chunk_size(monkeypatch):
    document = Document(
        page_content="First sentence. Second sentence.",
        metadata={},
    )

    embeddings = [
        np.array([1.0, 0.0]),
        np.array([1.0, 0.0]),
    ]

    chunker, _ = create_chunker(
        monkeypatch,
        embeddings,
        ChunkingConfig(
            chunk_size=25,
            chunk_overlap=0,
            similarity_threshold=0.55,
        ),
    )

    chunks = chunker.chunk([document])

    assert len(chunks) == 2
    assert chunks[0].page_content == "First sentence."
    assert chunks[1].page_content == "Second sentence."


def test_semantic_chunker_handles_single_sentence(monkeypatch):
    document = Document(
        page_content="Knowly is a RAG application.",
        metadata={"source": "guide.txt"},
    )

    chunker, provider = create_chunker(
        monkeypatch,
        [],
    )

    chunks = chunker.chunk([document])

    assert len(chunks) == 1
    assert chunks[0].page_content == "Knowly is a RAG application."
    assert chunks[0].metadata["source"] == "guide.txt"
    assert chunks[0].metadata["chunking_strategy"] == "semantic"
    assert provider.call_count == 0


def test_semantic_chunker_handles_empty_documents(monkeypatch):
    document = Document(
        page_content="   ",
        metadata={},
    )

    chunker, provider = create_chunker(
        monkeypatch,
        [],
    )

    chunks = chunker.chunk([document])

    assert chunks == []
    assert provider.call_count == 0
