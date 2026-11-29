from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """Provider-independent embedding interface (Phase 7+)."""

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding vector per input text."""
        ...
