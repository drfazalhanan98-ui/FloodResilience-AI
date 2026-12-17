"""In-memory cosine-similarity vector store using NumPy, with persistence."""
import json
import os
from pathlib import Path

import numpy as np

from rag.schemas import RetrievedChunk, TextChunk


class NumpyVectorStore:
    def __init__(self):
        self._chunks: list[TextChunk] = []
        self._vectors: np.ndarray | None = None

    @property
    def size(self) -> int:
        return len(self._chunks)

    @property
    def document_ids(self) -> set[str]:
        """Return document IDs represented in the current index."""
        return {chunk.document_id for chunk in self._chunks}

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

    def save(self, path: str | Path) -> None:
        """Persist vectors and JSON-serializable chunk provenance in one NPZ file."""
        if self._vectors is None:
            vectors = np.empty((0, 0), dtype=np.float32)
        else:
            vectors = self._vectors
        records = [
            {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "text": chunk.text,
                "metadata": chunk.metadata,
            }
            for chunk in self._chunks
        ]
        serialized = json.dumps(records, ensure_ascii=False)
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_name(destination.name + ".tmp")
        try:
            with temporary.open("wb") as handle:
                np.savez_compressed(handle, vectors=vectors, records=np.asarray(serialized))
            os.replace(temporary, destination)
        finally:
            if temporary.exists():
                temporary.unlink()

    @classmethod
    def load(cls, path: str | Path) -> "NumpyVectorStore":
        """Load a persisted index without enabling pickle deserialization."""
        source = Path(path)
        if not source.is_file():
            raise FileNotFoundError(source)
        with np.load(source, allow_pickle=False) as archive:
            if set(archive.files) != {"vectors", "records"}:
                raise ValueError("Index archive must contain vectors and records.")
            vectors = np.asarray(archive["vectors"], dtype=np.float32)
            raw_records = str(archive["records"].item())

        records = json.loads(raw_records)
        if not isinstance(records, list):
            raise ValueError("Persisted chunk records must be a list.")
        chunks = []
        for record in records:
            if (
                not isinstance(record, dict)
                or not {"chunk_id", "document_id", "text", "metadata"} <= record.keys()
                or not isinstance(record["chunk_id"], str)
                or not isinstance(record["document_id"], str)
                or not isinstance(record["text"], str)
                or not isinstance(record["metadata"], dict)
            ):
                raise ValueError("Persisted chunk record has an invalid structure.")
            chunks.append(TextChunk(
                chunk_id=record["chunk_id"],
                document_id=record["document_id"],
                text=record["text"],
                metadata=record["metadata"],
            ))

        if vectors.ndim != 2 or vectors.shape[0] != len(chunks):
            raise ValueError("Persisted vectors and chunk records do not align.")
        store = cls()
        if chunks:
            store.add(chunks, vectors)
        elif vectors.shape != (0, 0):
            raise ValueError("An empty index must have an empty (0, 0) vector matrix.")
        return store
