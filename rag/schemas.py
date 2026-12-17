"""Typed records used by the RAG pipeline."""
from dataclasses import dataclass, field
from typing import Any

@dataclass(frozen=True)
class Document:
    document_id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class TextChunk:
    chunk_id: str
    document_id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class RetrievedChunk:
    chunk: TextChunk
    score: float
