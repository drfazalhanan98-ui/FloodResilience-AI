"""Normalize retrieved passages into auditable evidence records."""
from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from rag.schemas import RetrievedChunk

# Only source fields already supplied by the document pipeline are exposed.
SOURCE_FIELDS = (
    "title",
    "issuing_organization",
    "publication_year",
    "source_url",
    "source_file",
    "source_sha256",
    "source_version",
    "page_number",
    "document_type",
    "geographic_relevance",
    "language",
    "verification_status",
    "license_status",
    "reviewer",
    "review_date",
    "permission_evidence",
    "chunk_index",
    "chunk_start_char",
    "chunk_end_char",
    "chunk_size_chars",
    "chunking_version",
)


def build_evidence_records(
    results: Sequence[RetrievedChunk],
) -> list[dict[str, Any]]:
    """Return stable, source-traceable records for retrieved chunks.

    Missing source metadata is omitted, never inferred. Similarity scores are
    retained as ranking signals and must not be interpreted as probabilities
    or factual-confidence values.
    """
    records: list[dict[str, Any]] = []
    seen_chunk_ids: set[str] = set()

    for position, result in enumerate(results):
        if not isinstance(result, RetrievedChunk):
            raise TypeError(
                f"Result at position {position} must be a RetrievedChunk."
            )

        chunk = result.chunk
        if not chunk.chunk_id or not chunk.document_id:
            raise ValueError("Retrieved chunks must have stable identifiers.")
        if not isinstance(chunk.text, str) or not chunk.text.strip():
            raise ValueError(f"Retrieved chunk {chunk.chunk_id} has empty text.")
        if chunk.chunk_id in seen_chunk_ids:
            raise ValueError(f"Duplicate retrieved chunk_id: {chunk.chunk_id}")
        if not isinstance(chunk.metadata, dict):
            raise ValueError(f"Chunk {chunk.chunk_id} metadata must be a dictionary.")

        score = float(result.score)
        if not math.isfinite(score):
            raise ValueError(f"Chunk {chunk.chunk_id} has a non-finite score.")

        source = {
            field: chunk.metadata[field]
            for field in SOURCE_FIELDS
            if field in chunk.metadata and chunk.metadata[field] is not None
        }
        records.append(
            {
                "evidence_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "chunk_id": chunk.chunk_id,
                "text": chunk.text,
                "similarity_score": score,
                "source": source,
            }
        )
        seen_chunk_ids.add(chunk.chunk_id)

    return records
