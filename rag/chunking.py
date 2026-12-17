"""Deterministic overlapping chunks with source-level provenance."""
from __future__ import annotations

import re

from rag.schemas import Document, TextChunk

CHUNKING_VERSION = "1.1"


def chunk_document(
    document: Document,
    chunk_size: int = 900,
    overlap: int = 120,
) -> list[TextChunk]:
    """Split normalized document text and preserve traceable character offsets.

    Offsets refer to the whitespace-normalized text used by this function,
    not byte offsets or positions in the original source file. Source metadata
    (including PDF page_number, source checksum, and registry fields) is copied
    unchanged into every chunk.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size.")
    if not isinstance(document.text, str):
        raise TypeError("document.text must be a string.")

    normalized_text = re.sub(r"\\s+", " ", document.text).strip()
    if not normalized_text:
        return []

    chunks: list[TextChunk] = []
    start = 0
    chunk_index = 0

    while start < len(normalized_text):
        end = min(start + chunk_size, len(normalized_text))
        if end < len(normalized_text):
            boundary = normalized_text.rfind(
                " ", start + chunk_size // 2, end
            )
            if boundary > start:
                end = boundary

        raw_segment = normalized_text[start:end]
        leading_trim = len(raw_segment) - len(raw_segment.lstrip())
        trailing_trim = len(raw_segment) - len(raw_segment.rstrip())
        content_start = start + leading_trim
        content_end = end - trailing_trim
        segment = normalized_text[content_start:content_end]

        if segment:
            metadata = dict(document.metadata)
            metadata.update(
                {
                    "chunk_index": chunk_index,
                    "chunk_start_char": content_start,
                    "chunk_end_char": content_end,
                    "chunk_size_chars": len(segment),
                    "configured_chunk_size_chars": chunk_size,
                    "configured_overlap_chars": overlap,
                    "chunking_version": CHUNKING_VERSION,
                }
            )
            chunks.append(
                TextChunk(
                    chunk_id=f"{document.document_id}::chunk-{chunk_index}",
                    document_id=document.document_id,
                    text=segment,
                    metadata=metadata,
                )
            )
            chunk_index += 1

        if end >= len(normalized_text):
            break
        start = max(end - overlap, start + 1)

    return chunks
