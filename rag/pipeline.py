"""End-to-end retrieval orchestration for evidence-grounded RAG prompts."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from rag.evidence import build_evidence_records
from rag.grounding import build_grounded_messages
from rag.retriever import RAGRetriever
from rag.schemas import Document


class RAGPipeline:
    """Connect document retrieval, evidence normalization, and grounded prompts.

    The pipeline does not call an LLM, download sources, or change registry
    eligibility. Callers must supply documents already loaded through the
    controlled ingestion workflow and an embedder implementing embed(texts).
    """

    def __init__(self, embedder: Any):
        self.retriever = RAGRetriever(embedder)

    @property
    def indexed_chunk_count(self) -> int:
        return self.retriever.indexed_chunk_count

    def index_documents(
        self,
        documents: Sequence[Document],
        *,
        chunk_size: int = 900,
        overlap: int = 120,
    ) -> int:
        """Index eligible documents using the retriever's fail-closed gate."""
        return self.retriever.index_documents(
            documents, chunk_size=chunk_size, overlap=overlap
        )

    def save_index(self, path: str | Path) -> None:
        """Persist the current vector index and its chunk-level provenance."""
        self.retriever.save_index(path)

    @classmethod
    def load_index(cls, path: str | Path, embedder: Any) -> "RAGPipeline":
        """Restore a persisted index using its original embedding model/version.

        The caller is responsible for supplying an embedder compatible with
        the one used when the index was created.
        """
        pipeline = cls(embedder)
        pipeline.retriever = RAGRetriever.load_index(path, embedder)
        return pipeline

    def retrieve_evidence(
        self, question: str, *, top_k: int = 5
    ) -> list[dict[str, Any]]:
        """Retrieve relevant chunks and normalize them as auditable evidence."""
        retrieved = self.retriever.retrieve(question, top_k=top_k)
        return build_evidence_records(retrieved)

    def build_messages(
        self, question: str, *, top_k: int = 5
    ) -> list[dict[str, str]]:
        """Build grounded chat messages from the current index."""
        evidence = self.retrieve_evidence(question, top_k=top_k)
        return build_grounded_messages(question, evidence)
