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

    @property
    def document_metadata(self) -> dict[str, dict]:
        """Return the first stored chunk's metadata for each document."""
        metadata: dict[str, dict] = {}
        for chunk in self._chunks:
            metadata.setdefault(chunk.document_id, dict(chunk.metadata))
        return metadata

    @property
    def document_fingerprints(self) -> dict[str, str]:
        """Return normalized-content fingerprints stored for indexed documents."""
        fingerprints: dict[str, str] = {}
        for chunk in self._chunks:
            fingerprint = chunk.metadata.get("rag_content_sha256")
            if isinstance(fingerprint, str) and fingerprint:
                fingerprints.setdefault(chunk.document_id, fingerprint)
        return fingerprints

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

    def remove_document(self, document_id: str) -> int:
        """Remove every chunk for one document and return the number removed."""
        if not isinstance(document_id, str) or not document_id:
            raise ValueError("document_id must be a non-empty string.")
        keep = [index for index, chunk in enumerate(self._chunks) if chunk.document_id != document_id]
        removed = len(self._chunks) - len(keep)
        if not removed:
            return 0
        self._chunks = [self._chunks[index] for index in keep]
        if not keep:
            self._vectors = None
        else:
            self._vectors = self._vectors[keep]
        return removed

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

    def save(self, path: str | Path, *, embedding_identity: dict[str, str]) -> None:
        """Persist vectors, provenance, and the exact declared embedder identity."""
        if not isinstance(embedding_identity, dict) or not embedding_identity:
            raise ValueError("A non-empty embedding identity is required.")
        vectors = self._vectors if self._vectors is not None else np.empty((0, 0), dtype=np.float32)
        records = [
            {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "text": chunk.text,
                "metadata": chunk.metadata,
            }
            for chunk in self._chunks
        ]
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_name(destination.name + ".tmp")
        try:
            with temporary.open("wb") as handle:
                np.savez_compressed(
                    handle,
                    vectors=vectors,
                    records=np.asarray(json.dumps(records, ensure_ascii=False)),
                    embedding_identity=np.asarray(json.dumps(embedding_identity, ensure_ascii=False, sort_keys=True)),
                )
            os.replace(temporary, destination)
        finally:
            if temporary.exists():
                temporary.unlink()

    @classmethod
    def load(
        cls,
        path: str | Path,
        *,
        expected_embedding_identity: dict[str, str],
    ) -> "NumpyVectorStore":
        """Load only when the archive's recorded embedding identity matches."""
        source = Path(path)
        if not source.is_file():
            raise FileNotFoundError(source)
        if not isinstance(expected_embedding_identity, dict) or not expected_embedding_identity:
            raise ValueError("A non-empty expected embedding identity is required.")
        with np.load(source, allow_pickle=False) as archive:
            required = {"vectors", "records", "embedding_identity"}
            if set(archive.files) != required:
                raise ValueError(
                    "Index archive is missing embedding identity metadata; "
                    "legacy indexes must be rebuilt before they can be restored."
                )
            vectors = np.asarray(archive["vectors"], dtype=np.float32)
            raw_records = str(archive["records"].item())
            raw_identity = str(archive["embedding_identity"].item())

        stored_identity = json.loads(raw_identity)
        if not isinstance(stored_identity, dict) or stored_identity != expected_embedding_identity:
            raise ValueError(
                "Embedding model identity mismatch. Rebuild the index with the "
                "requested provider, model, and revision."
            )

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
