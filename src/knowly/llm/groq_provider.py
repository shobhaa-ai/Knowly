
from functools import lru_cache

from langchain_groq import ChatGroq

from src.knowly.core.config import settings
from src.knowly.llm.base import BaseLLMProvider


class GroqProvider(BaseLLMProvider):

    def get_model(self) -> ChatGroq:

        if not settings.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is not configured."
            )

        return ChatGroq(
            model=settings.GROQ_MODEL_NAME,
            temperature=settings.GROQ_TEMPERATURE,
            api_key=settings.GROQ_API_KEY,
        )


@lru_cache(maxsize=1)
def get_llm_provider() -> GroqProvider:
    return GroqProvider()


@lru_cache(maxsize=1)
def get_chat_model() -> ChatGroq:
    return get_llm_provider().get_model()
