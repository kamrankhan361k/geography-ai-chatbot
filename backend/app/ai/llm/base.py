from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Provider-independent LLM interface.

    Implementations: LocalLLM, OpenAIProvider, MockProvider (Phase 6+).
    """

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate a completion for the given prompt."""
        ...
