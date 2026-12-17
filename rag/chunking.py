"""Deterministic overlapping text chunking."""
import re
from rag.schemas import Document, TextChunk

def chunk_document(document: Document, chunk_size: int = 900, overlap: int = 120) -> list[TextChunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size.")
    text = re.sub(r"\\s+", " ", document.text).strip()
    if not text:
        return []
    result, start, index = [], 0, 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        segment = text[start:end].strip()
        if segment:
            metadata = dict(document.metadata)
            metadata["chunk_index"] = index
            result.append(TextChunk(f"{document.document_id}::chunk-{index}", document.document_id, segment, metadata))
            index += 1
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return result
