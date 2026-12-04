import pytest

from knowly.chunking.config import ChunkingConfig
from knowly.chunking.factory import ChunkerFactory
from knowly.chunking.strategies.fixed import FixedSizeChunker
from knowly.chunking.strategies.recursive import RecursiveChunker
from knowly.chunking.strategies.semantic import SemanticChunker


@pytest.mark.parametrize(
    ("strategy", "expected_class"),
    [
        ("fixed", FixedSizeChunker),
        ("recursive", RecursiveChunker),
        ("semantic", SemanticChunker),
    ],
)
def test_factory_returns_correct_chunker(strategy, expected_class):
    chunker = ChunkerFactory.get_chunker(
        strategy=strategy,
        config=ChunkingConfig(),
    )

    assert isinstance(chunker, expected_class)


def test_factory_is_case_insensitive():
    chunker = ChunkerFactory.get_chunker(
        strategy="RECURSIVE",
        config=ChunkingConfig(),
    )

    assert isinstance(chunker, RecursiveChunker)


def test_factory_passes_config_to_chunker():
    config = ChunkingConfig(
        chunk_size=500,
        chunk_overlap=100,
    )

    chunker = ChunkerFactory.get_chunker(
        strategy="fixed",
        config=config,
    )

    assert chunker.config is config


def test_factory_rejects_unsupported_strategy():
    with pytest.raises(
        ValueError,
        match="Unsupported chunking strategy",
    ):
        ChunkerFactory.get_chunker(
            strategy="unknown",
            config=ChunkingConfig(),
        )
