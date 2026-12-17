"""Document indexing and evidence retrieval orchestration."""
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from rag.chunking import chunk_document
from rag.embedding_identity import get_embedding_identity
from rag.registry import is_retrieval_eligible
from rag.schemas import Document, RetrievedChunk, TextChunk
from rag.vector_store import NumpyVectorStore


class RAGRetriever:
    def __init__(self, embedder):
        if not hasattr(embedder, "embed"):
            raise TypeError("embedder must provide an embed(texts) method.")
        self.embedder = embedder
        self.store = NumpyVectorStore()
        self._indexed_document_ids: set[str] = set()

    @property
    def indexed_chunk_count(self) -> int:
        return self.store.size

    def index_documents(
        self,
        documents: Sequence[Document],
        *,
        chunk_size: int = 900,
        overlap: int = 120,
    ) -> int:
        """Index only documents whose registry metadata passes the eligibility gate."""
        new_docs = [
            doc for doc in documents
            if doc.document_id not in self._indexed_document_ids
        ]
        ineligible = [
            doc.document_id for doc in new_docs
            if not is_retrieval_eligible(doc.metadata)
        ]
        if ineligible:
            raise ValueError(
                "Refusing to index ineligible document(s): "
                + ", ".join(ineligible)
            )

        chunks: list[TextChunk] = []
        for document in new_docs:
            chunks.extend(chunk_document(document, chunk_size, overlap))
        if not chunks:
            return 0

        vectors = np.asarray(
            self.embedder.embed([chunk.text for chunk in chunks]),
            dtype=np.float32,
        )
        self.store.add(chunks, vectors)
        self._indexed_document_ids.update(doc.document_id for doc in new_docs)
        return len(chunks)

    def save_index(self, path: str | Path) -> None:
        """Persist the index with explicit provider/model/revision identity."""
        identity = get_embedding_identity(self.embedder)
        self.store.save(path, embedding_identity=identity)

    @classmethod
    def load_index(cls, path: str | Path, embedder) -> "RAGRetriever":
        """Restore only when the supplied embedder identity exactly matches."""
        identity = get_embedding_identity(embedder)
        retriever = cls(embedder)
        retriever.store = NumpyVectorStore.load(
            path, expected_embedding_identity=identity
        )
        retriever._indexed_document_ids = retriever.store.document_ids
        return retriever

    def retrieve(self, query: str, *, top_k: int = 5) -> list[RetrievedChunk]:
        if not query or not query.strip():
            raise ValueError("Enter a non-empty retrieval query.")
        if self.store.size == 0:
            return []
        vectors = np.asarray(
            self.embedder.embed([query.strip()]),
            dtype=np.float32,
        )
        if vectors.ndim != 2 or vectors.shape[0] != 1:
            raise ValueError("Embedder must return one 2D vector for the query.")
        return self.store.search(vectors[0], top_k=top_k)
