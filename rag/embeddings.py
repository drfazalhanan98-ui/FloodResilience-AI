"""Optional local semantic embedding adapter."""
from collections.abc import Sequence

import numpy as np


class SentenceTransformerEmbedder:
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
        """Identity used to prevent incompatible persisted-index restoration."""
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
            self._model = SentenceTransformer(self.model_name, revision=self.model_revision if self.model_revision != "unspecified" else None)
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
