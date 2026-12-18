"""Lightweight local embedding adapters for the RAG pipeline."""
from __future__ import annotations

import hashlib
import re
from collections import Counter
from collections.abc import Sequence

import numpy as np


class HashingEmbedder:
    """Dependency-light lexical feature hashing; deterministic, not semantic."""

    def __init__(self, dimensions: int = 512):
        if not isinstance(dimensions, int) or dimensions < 64:
            raise ValueError("dimensions must be an integer of at least 64.")
        self.dimensions = dimensions

    @property
    def model_identity(self) -> dict[str, str]:
        return {
            "provider": "builtin",
            "model": f"word-ngram-feature-hash-{self.dimensions}",
            "revision": "1",
        }

    @staticmethod
    def _features(text: str) -> list[str]:
        tokens = re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)
        features = list(tokens)
        features.extend(f"{left}_{right}" for left, right in zip(tokens, tokens[1:]))
        return features

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self.dimensions), dtype=np.float32)
        matrix = np.zeros((len(texts), self.dimensions), dtype=np.float32)
        for row, text in enumerate(texts):
            counts = Counter(self._features(str(text)))
            for feature, count in counts.items():
                digest = hashlib.blake2b(
                    feature.encode("utf-8"), digest_size=16
                ).digest()
                index = int.from_bytes(digest[:8], "little") % self.dimensions
                sign = 1.0 if digest[8] & 1 else -1.0
                matrix[row, index] += sign * (1.0 + np.log(float(count)))
            norm = float(np.linalg.norm(matrix[row]))
            if norm:
                matrix[row] /= norm
        return matrix


class SentenceTransformerEmbedder:
    """Optional semantic embeddings; requires requirements-rag.txt."""

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        *,
        model_revision: str = "unspecified",
    ):
        if not model_name.strip() or not model_revision.strip():
            raise ValueError("Model name and revision must be non-empty.")
        self.model_name = model_name
        self.model_revision = model_revision
        self._model = None

    @property
    def model_identity(self) -> dict[str, str]:
        return {
            "provider": "sentence-transformers",
            "model": self.model_name,
            "revision": self.model_revision,
        }

    def _get_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError("Install requirements-rag.txt for semantic embeddings.") from exc
            self._model = SentenceTransformer(
                self.model_name,
                revision=self.model_revision if self.model_revision != "unspecified" else None,
            )
        return self._model

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, 0), dtype=np.float32)
        vectors = self._get_model().encode(
            list(texts),
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return np.asarray(vectors, dtype=np.float32)
