from __future__ import annotations

import hashlib
import math
import re
from functools import cached_property

from app.core.config import Settings

try:
    from sentence_transformers import SentenceTransformer
except Exception:  # pragma: no cover
    SentenceTransformer = None


class EmbeddingService:
    def __init__(self, settings: Settings, dimension: int = 384) -> None:
        self.settings = settings
        self.dimension = dimension

    @cached_property
    def model(self) -> object | None:
        if SentenceTransformer is None:
            return None
        try:
            model = SentenceTransformer(self.settings.embedding_model_name)
            dimension = getattr(model, "get_sentence_embedding_dimension", lambda: self.dimension)()
            if isinstance(dimension, int) and dimension > 0:
                self.dimension = dimension
            return model
        except Exception:  # pragma: no cover
            return None

    def embed_text(self, text: str) -> list[float]:
        if self.model is not None:
            return [float(value) for value in self.model.encode(text, normalize_embeddings=True)]
        return self._hashed_embedding(text)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if self.model is not None:
            embeddings = self.model.encode(texts, normalize_embeddings=True)
            return [[float(value) for value in vector] for vector in embeddings]
        return [self._hashed_embedding(text) for text in texts]

    def cosine_similarity(self, left: list[float], right: list[float]) -> float:
        numerator = sum(a * b for a, b in zip(left, right))
        left_norm = math.sqrt(sum(value * value for value in left))
        right_norm = math.sqrt(sum(value * value for value in right))
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return numerator / (left_norm * right_norm)

    def _hashed_embedding(self, text: str) -> list[float]:
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        vector = [0.0] * self.dimension
        if not tokens:
            return vector
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]
