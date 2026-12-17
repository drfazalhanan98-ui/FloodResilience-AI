"""In-memory cosine-similarity vector store using NumPy."""
import numpy as np
from rag.schemas import RetrievedChunk, TextChunk

class NumpyVectorStore:
    def __init__(self):
        self._chunks: list[TextChunk] = []
        self._vectors: np.ndarray | None = None

    @property
    def size(self) -> int:
        return len(self._chunks)

    def add(self, chunks: list[TextChunk], vectors: np.ndarray) -> None:
        vectors = np.asarray(vectors, dtype=np.float32)
        if vectors.ndim != 2 or vectors.shape[0] != len(chunks):
            raise ValueError("Provide one 2D embedding vector for each chunk.")
        if not chunks:
            return
        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings must contain only finite values.")
        if self._vectors is not None and vectors.shape[1] != self._vectors.shape[1]:
            raise ValueError("Embedding dimensions must match the existing index.")
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        normalized = np.divide(vectors, norms, out=np.zeros_like(vectors), where=norms != 0)
        self._vectors = normalized if self._vectors is None else np.vstack([self._vectors, normalized])
        self._chunks.extend(chunks)

    def search(self, query_vector: np.ndarray, top_k: int = 5) -> list[RetrievedChunk]:
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")
        if self._vectors is None or not self._chunks:
            return []
        query = np.asarray(query_vector, dtype=np.float32).reshape(-1)
        if query.shape[0] != self._vectors.shape[1]:
            raise ValueError("Query embedding dimension does not match the index.")
        if not np.isfinite(query).all():
            raise ValueError("Query embedding must contain only finite values.")
        norm = np.linalg.norm(query)
        if norm == 0:
            return []
        scores = self._vectors @ (query / norm)
        order = np.argsort(-scores, kind="stable")[:top_k]
        return [RetrievedChunk(self._chunks[int(i)], float(scores[i])) for i in order]
