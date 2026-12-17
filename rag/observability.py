"""Privacy-conscious diagnostic records for RAG retrieval operations."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


@dataclass(frozen=True)
class RetrievalTrace:
    """Metadata-only trace for one retrieval attempt.

    Deliberately excludes the user query, retrieved passage text, source URLs,
    credentials, and exception messages.
    """

    trace_id: str
    started_at_utc: str
    duration_ms: float
    top_k: int
    indexed_chunk_count: int
    retrieved_chunk_count: int
    document_ids: tuple[str, ...]
    evidence_ids: tuple[str, ...]
    status: str
    error_type: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-friendly copy without exposing query or passage text."""
        record = asdict(self)
        record["document_ids"] = list(self.document_ids)
        record["evidence_ids"] = list(self.evidence_ids)
        return record


def new_trace_id() -> str:
    """Create an opaque identifier for a retrieval operation."""
    return str(uuid4())


def utc_timestamp() -> str:
    """Return an ISO-8601 UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()
