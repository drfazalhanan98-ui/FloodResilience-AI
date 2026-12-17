"""Document indexing and evidence retrieval orchestration."""
from collections.abc import Sequence
import hashlib
from pathlib import Path

import numpy as np

from rag.chunking import chunk_document
from rag.embedding_identity import get_embedding_identity
from rag.registry import is_retrieval_eligible
from rag.schemas import Document, RetrievedChunk, TextChunk
from rag.vector_store import NumpyVectorStore


def _content_fingerprint(text: str) -> str:
    """Hash normalized extracted text, independent of filename and whitespace."""
    normalized = " ".join(text.split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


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
        """Index eligible documents once; reject content collisions and silent version changes."""
        fingerprints = self.store.document_fingerprints
        existing_ids = self.store.document_ids
        new_docs: list[Document] = []
        batch_ids: dict[str, str] = {}
        batch_fingerprints: dict[str, str] = {}
        for document in documents:
            if not isinstance(document, Document):
                raise TypeError("documents must contain Document records.")
            fingerprint = _content_fingerprint(document.text)
            previous_batch = batch_ids.get(document.document_id)
            if previous_batch is not None:
                if previous_batch != fingerprint:
                    raise ValueError(
                        f"Document ID {document.document_id} appears with different content in one batch."
                    )
                continue
            batch_ids[document.document_id] = fingerprint

            if document.document_id in existing_ids:
                if fingerprints.get(document.document_id) == fingerprint:
                    continue
                raise ValueError(
                    f"Document {document.document_id} has changed content. "
                    "Use replace_document with a new source_version."
                )

            other_id = batch_fingerprints.get(fingerprint)
            if other_id is None:
                other_id = next(
                    (doc_id for doc_id, value in fingerprints.items() if value == fingerprint),
                    None,
                )
            if other_id is not None and other_id != document.document_id:
                raise ValueError(
                    f"Duplicate content detected for document IDs {other_id} and "
                    f"{document.document_id}; review the source registry before indexing."
                )
            batch_fingerprints[fingerprint] = document.document_id
            new_docs.append(document)

        ineligible = [
            doc.document_id for doc in new_docs
            if not is_retrieval_eligible(doc.metadata)
        ]
        if ineligible:
            raise ValueError(
                "Refusing to index ineligible document(s): " + ", ".join(ineligible)
            )

        chunks: list[TextChunk] = []
        for document in new_docs:
            metadata = dict(document.metadata)
            metadata["rag_content_sha256"] = _content_fingerprint(document.text)
            fingerprinted_document = Document(document.document_id, document.text, metadata)
            chunks.extend(chunk_document(fingerprinted_document, chunk_size, overlap))
        if not chunks:
            return 0

        vectors = np.asarray(
            self.embedder.embed([chunk.text for chunk in chunks]),
            dtype=np.float32,
        )
        self.store.add(chunks, vectors)
        self._indexed_document_ids.update(doc.document_id for doc in new_docs)
        return len(chunks)

    def replace_document(
        self,
        document: Document,
        *,
        chunk_size: int = 900,
        overlap: int = 120,
    ) -> int:
        """Replace an indexed document only when its curator-recorded version changes."""
        if not isinstance(document, Document):
            raise TypeError("document must be a Document record.")
        if document.document_id not in self.store.document_ids:
            raise KeyError(f"Document is not currently indexed: {document.document_id}")
        if not is_retrieval_eligible(document.metadata):
            raise ValueError(
                f"Refusing to replace with ineligible document: {document.document_id}"
            )

        previous_metadata = self.store.document_metadata[document.document_id]
        previous_version = previous_metadata.get("source_version") or previous_metadata.get("version") or "unversioned"
        new_version = document.metadata.get("source_version") or document.metadata.get("version") or "unversioned"
        if str(previous_version).strip() == str(new_version).strip():
            raise ValueError(
                "A changed document must have a new source_version before replacement."
            )

        fingerprint = _content_fingerprint(document.text)
        for other_id, other_fingerprint in self.store.document_fingerprints.items():
            if other_id != document.document_id and other_fingerprint == fingerprint:
                raise ValueError(
                    f"Replacement content duplicates the indexed document {other_id}."
                )

        metadata = dict(document.metadata)
        metadata["rag_content_sha256"] = fingerprint
        fingerprinted_document = Document(document.document_id, document.text, metadata)
        chunks = chunk_document(fingerprinted_document, chunk_size, overlap)
        if not chunks:
            raise ValueError("Replacement document contains no indexable text.")

        vectors = np.asarray(
            self.embedder.embed([chunk.text for chunk in chunks]),
            dtype=np.float32,
        )
        # Validate before removing the previous version so a bad embedding cannot destroy it.
        if vectors.ndim != 2 or vectors.shape[0] != len(chunks):
            raise ValueError("Embedder must return one 2D vector for each replacement chunk.")
        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings must contain only finite values.")
        current_vectors = self.store._vectors
        if current_vectors is not None and vectors.shape[1] != current_vectors.shape[1]:
            raise ValueError("Embedding dimensions must match the existing index.")

        self.store.remove_document(document.document_id)
        self.store.add(chunks, vectors)
        self._indexed_document_ids = self.store.document_ids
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
