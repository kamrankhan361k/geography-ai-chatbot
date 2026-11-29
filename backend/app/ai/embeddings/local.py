"""LocalEmbedding (assignment section 27): fully offline, deterministic
hashing-based bag-of-embeddings vectorizer.

Baseline implementation - no model download required. Swap for
sentence-transformers or an external API behind EmbeddingProvider for
production quality.

Properties: deterministic, L2-normalized, cosine-comparable.
"""

import hashlib
import math
import re

from app.ai.embeddings.base import EmbeddingProvider

_TOKEN_RE = re.compile(r"[a-z0-9]+")


class LocalEmbedding(EmbeddingProvider):
    def __init__(self, dim: int = 512):
        self.dim = dim

    def _vector(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        tokens = _TOKEN_RE.findall(text.lower())
        for tok in tokens:
            digest = hashlib.md5(tok.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "little") % self.dim
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(t) for t in texts]

    @staticmethod
    def cosine(a: list[float], b: list[float]) -> float:
        return sum(x * y for x, y in zip(a, b))  # vectors are pre-normalized
