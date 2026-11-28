
from abc import ABC, abstractmethod

from langchain_core.language_models import BaseChatModel


class BaseLLMProvider(ABC):

    @abstractmethod
    def get_model(self) -> BaseChatModel:
        """Return the configured chat model."""
        pass
