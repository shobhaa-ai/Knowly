import pytest

from knowly.chunking.config import ChunkingConfig


def test_chunking_config_uses_default_values():
    config = ChunkingConfig()

    assert config.chunk_size == 1000
    assert config.chunk_overlap == 200
    assert config.similarity_threshold == 0.55


def test_chunking_config_accepts_custom_values():
    config = ChunkingConfig(
        chunk_size=500,
        chunk_overlap=100,
        similarity_threshold=0.7,
    )

    assert config.chunk_size == 500
    assert config.chunk_overlap == 100
    assert config.similarity_threshold == 0.7


def test_chunking_config_rejects_zero_chunk_size():
    with pytest.raises(ValueError, match="chunk_size must be greater than zero"):
        ChunkingConfig(chunk_size=0)


def test_chunking_config_rejects_negative_chunk_size():
    with pytest.raises(ValueError, match="chunk_size must be greater than zero"):
        ChunkingConfig(chunk_size=-100)


def test_chunking_config_rejects_negative_overlap():
    with pytest.raises(ValueError, match="chunk_overlap cannot be negative"):
        ChunkingConfig(chunk_overlap=-1)


def test_chunking_config_rejects_overlap_equal_to_chunk_size():
    with pytest.raises(
        ValueError,
        match="chunk_overlap must be smaller than chunk_size",
    ):
        ChunkingConfig(chunk_size=100, chunk_overlap=100)


@pytest.mark.parametrize("threshold", [-1, 1])
def test_chunking_config_accepts_threshold_boundaries(threshold):
    config = ChunkingConfig(similarity_threshold=threshold)

    assert config.similarity_threshold == threshold


@pytest.mark.parametrize("threshold", [-1.1, 1.1])
def test_chunking_config_rejects_out_of_range_threshold(threshold):
    with pytest.raises(
        ValueError,
        match="similarity_threshold must be between -1 and 1",
    ):
        ChunkingConfig(similarity_threshold=threshold)


def test_chunking_config_is_immutable():
    config = ChunkingConfig()

    with pytest.raises(AttributeError):
        config.chunk_size = 500
