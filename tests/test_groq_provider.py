from unittest.mock import MagicMock

import pytest

from knowly.core.config import settings
from knowly.llm import groq_provider


def test_groq_provider_rejects_missing_api_key(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")

    provider = groq_provider.GroqProvider()

    with pytest.raises(ValueError, match="GROQ_API_KEY is not configured"):
        provider.get_model()


def test_groq_provider_creates_chat_model(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    monkeypatch.setattr(settings, "GROQ_MODEL_NAME", "test-model")
    monkeypatch.setattr(settings, "GROQ_TEMPERATURE", 0)

    model = MagicMock()
    model_class = MagicMock(return_value=model)

    monkeypatch.setattr(
        groq_provider,
        "ChatGroq",
        model_class,
    )

    provider = groq_provider.GroqProvider()

    assert provider.get_model() is model

    model_class.assert_called_once_with(
        model="test-model",
        temperature=0,
        api_key="test-key",
    )
