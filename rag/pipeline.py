"""End-to-end retrieval orchestration for evidence-grounded RAG prompts."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from time import perf_counter_ns
from typing import Any

from rag.evidence import build_evidence_records
from rag.grounding import build_grounded_messages
from rag.observability import RetrievalTrace, new_trace_id, utc_timestamp
from rag.retriever import RAGRetriever
from rag.schemas import Document


class RAGPipeline:
    """Connect document retrieval, evidence normalization, and grounded prompts."""

    def __init__(
        self,
        embedder: Any,
        *,
        trace_callback: Callable[[RetrievalTrace], None] | None = None,
    ):
        self.retriever = RAGRetriever(embedder)
        self.trace_callback = trace_callback
        self.last_trace: RetrievalTrace | None = None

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

    def replace_document(
        self,
        document: Document,
        *,
        chunk_size: int = 900,
        overlap: int = 120,
    ) -> int:
        """Replace an indexed source after its curator-recorded version changes."""
        return self.retriever.replace_document(
            document, chunk_size=chunk_size, overlap=overlap
        )

    def save_index(self, path: str | Path) -> None:
        """Persist vectors, provenance, and embedding-model identity."""
        self.retriever.save_index(path)

    @classmethod
    def load_index(cls, path: str | Path, embedder: Any) -> "RAGPipeline":
        """Restore only with the exact provider/model/revision used at indexing."""
        pipeline = cls(embedder)
        pipeline.retriever = RAGRetriever.load_index(path, embedder)
        return pipeline

    def _emit_trace(self, trace: RetrievalTrace) -> None:
        """Keep the latest trace and isolate retrieval from telemetry failures."""
        self.last_trace = trace
        if self.trace_callback is not None:
            try:
                self.trace_callback(trace)
            except Exception:
                # Observability must never make retrieval unavailable.
                pass

    def retrieve_evidence(
        self, question: str, *, top_k: int = 5
    ) -> list[dict[str, Any]]:
        """Retrieve evidence and emit a privacy-safe diagnostic trace.

        The question, evidence text, source URLs, exception message, and
        credentials are never included in the trace.
        """
        started_at = utc_timestamp()
        start_ns = perf_counter_ns()
        trace_id = new_trace_id()
        try:
            retrieved = self.retriever.retrieve(question, top_k=top_k)
            evidence = build_evidence_records(retrieved)
        except Exception as exc:
            trace = RetrievalTrace(
                trace_id=trace_id,
                started_at_utc=started_at,
                duration_ms=(perf_counter_ns() - start_ns) / 1_000_000,
                top_k=top_k,
                indexed_chunk_count=self.indexed_chunk_count,
                retrieved_chunk_count=0,
                document_ids=(),
                evidence_ids=(),
                status="error",
                error_type=type(exc).__name__,
            )
            self._emit_trace(trace)
            raise

        trace = RetrievalTrace(
            trace_id=trace_id,
            started_at_utc=started_at,
            duration_ms=(perf_counter_ns() - start_ns) / 1_000_000,
            top_k=top_k,
            indexed_chunk_count=self.indexed_chunk_count,
            retrieved_chunk_count=len(evidence),
            document_ids=tuple(dict.fromkeys(item["document_id"] for item in evidence)),
            evidence_ids=tuple(item["evidence_id"] for item in evidence),
            status="success",
        )
        self._emit_trace(trace)
        return evidence

    def build_messages(
        self, question: str, *, top_k: int = 5
    ) -> list[dict[str, str]]:
        """Build grounded chat messages from the current index."""
        evidence = self.retrieve_evidence(question, top_k=top_k)
        return build_grounded_messages(question, evidence)
