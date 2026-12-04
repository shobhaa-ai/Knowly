import numpy as np
import pytest

from knowly.embeddings import sentence_transformer


@pytest.fixture
def fake_model(monkeypatch):
    class FakeModel:
        def __init__(self):
            self.encode_calls = []

        def encode(self, texts, **kwargs):
            self.encode_calls.append((texts, kwargs))

            if isinstance(texts, str):
                return np.array([0.1, 0.2, 0.3])

            return np.array(
                [
                    [0.1, 0.2, 0.3],
                    [0.4, 0.5, 0.6],
                ]
            )

    model = FakeModel()

    def fake_sentence_transformer(model_name):
        return model

    monkeypatch.setattr(
        sentence_transformer,
        "SentenceTransformer",
        fake_sentence_transformer,
    )

    monkeypatch.setattr(
        sentence_transformer.SentenceTransformerProvider,
        "_model",
        None,
    )

    return model


def test_provider_loads_model(fake_model):
    provider = sentence_transformer.SentenceTransformerProvider()

    assert provider.model is fake_model


def test_provider_reuses_cached_model(fake_model):
    first_provider = sentence_transformer.SentenceTransformerProvider()
    second_provider = sentence_transformer.SentenceTransformerProvider()

    assert first_provider.model is second_provider.model
    assert first_provider.model is fake_model


def test_embed_documents_returns_model_embeddings(fake_model):
    provider = sentence_transformer.SentenceTransformerProvider()

    texts = ["First document", "Second document"]

    embeddings = provider.embed_documents(texts)

    assert embeddings.shape == (2, 3)

    encoded_texts, kwargs = fake_model.encode_calls[0]

    assert encoded_texts == texts
    assert kwargs["normalize_embeddings"] is True
    assert kwargs["convert_to_numpy"] is True
    assert kwargs["show_progress_bar"] is False


def test_embed_query_returns_python_list(fake_model):
    provider = sentence_transformer.SentenceTransformerProvider()

    embedding = provider.embed_query("What is Knowly?")

    assert embedding == [0.1, 0.2, 0.3]
    assert isinstance(embedding, list)

    encoded_text, kwargs = fake_model.encode_calls[0]

    assert encoded_text == "What is Knowly?"
    assert kwargs["normalize_embeddings"] is True
    assert kwargs["convert_to_numpy"] is True
