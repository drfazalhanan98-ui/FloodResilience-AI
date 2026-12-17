"""Controlled document ingestion with registry lookup and provenance."""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from rag.document_loader import load_pdf_document, load_text_document
from rag.registry import get_registry_record, is_retrieval_eligible
from rag.schemas import Document

SUPPORTED_SUFFIXES = {".txt", ".md", ".markdown", ".pdf"}


def sha256_file(path: str | Path) -> str:
    """Return the SHA-256 checksum of a local source file."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ingest_registered_document(
    path: str | Path, record: dict[str, Any]
) -> list[Document]:
    """Load an eligible source and attach auditable file provenance.

    This function does not verify sources or grant reuse permission.
    """
    if not isinstance(record, dict):
        raise TypeError("record must be a registry document object.")
    if not is_retrieval_eligible(record):
        document_id = record.get("document_id", "<unknown>")
        raise ValueError(
            f"Refusing to ingest ineligible document: {document_id}. "
            "Verification, permitted license, reviewer, review date, and "
            "permission evidence are required."
        )
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Source document does not exist: {source}")
    suffix = source.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ValueError("Supported ingestion formats are .pdf, .txt, .md, and .markdown.")
    metadata = {
        **record,
        "source_file": source.name,
        "source_path": str(source),
        "source_sha256": sha256_file(source),
        "source_size_bytes": source.stat().st_size,
        "source_version": str(record.get("version") or "unversioned"),
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "ingestion_status": "extracted",
    }
    if suffix == ".pdf":
        return load_pdf_document(source, document_id=record["document_id"], metadata=metadata)
    return [load_text_document(source, document_id=record["document_id"], metadata=metadata)]


def ingest_from_registry(
    registry_path: str | Path, document_id: str, source_path: str | Path
) -> list[Document]:
    """Resolve a stable registry ID, enforce eligibility, then ingest a local file.

    No URL downloading, permission inference, or automatic vector indexing occurs.
    """
    record = get_registry_record(registry_path, document_id)
    return ingest_registered_document(source_path, record)
