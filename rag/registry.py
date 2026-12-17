"""Source registry validation, persistence, and retrieval eligibility rules."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

VERIFICATION_STATES = {"unverified", "reviewed", "verified", "restricted"}
LICENSE_STATES = {
    "open_access", "public_domain", "permission_granted", "internal_only", "unknown"
}
PERMITTED_LICENSE_STATES = {"open_access", "public_domain", "permission_granted"}
REQUIRED_FIELDS = {
    "document_id", "title", "issuing_organization", "publication_year",
    "source_url", "document_type", "geographic_relevance", "language",
    "license_status", "verification_status",
}


def validate_registry(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Validate registry records without inventing missing bibliographic data."""
    if not isinstance(records, list):
        raise ValueError("Registry documents must be a list.")
    seen: set[str] = set()
    validated: list[dict[str, Any]] = []
    for position, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"Document record {position} must be an object.")
        missing = REQUIRED_FIELDS - record.keys()
        if missing:
            raise ValueError(
                f"Document record {position} is missing fields: {', '.join(sorted(missing))}"
            )
        document_id = record["document_id"]
        title = record["title"]
        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError(f"Document record {position} has an empty document_id.")
        if document_id in seen:
            raise ValueError(f"Duplicate document_id: {document_id}")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Document {document_id} has an empty title.")
        year = record["publication_year"]
        if year is not None and (
            not isinstance(year, int) or isinstance(year, bool) or year < 1800 or year > 2200
        ):
            raise ValueError(f"Document {document_id} has an invalid publication_year.")
        if record["verification_status"] not in VERIFICATION_STATES:
            raise ValueError(f"Document {document_id} has an invalid verification_status.")
        if record["license_status"] not in LICENSE_STATES:
            raise ValueError(f"Document {document_id} has an invalid license_status.")
        for field in ("issuing_organization", "document_type", "geographic_relevance", "language"):
            value = record[field]
            if value is not None and not isinstance(value, str):
                raise ValueError(f"Document {document_id}: {field} must be a string or null.")
        validated.append(dict(record))
        seen.add(document_id)
    return validated


def is_retrieval_eligible(record: dict[str, Any]) -> bool:
    """Compute eligibility from safeguards; never trust a stored eligibility flag."""
    return (
        record.get("verification_status") == "verified"
        and record.get("license_status") in PERMITTED_LICENSE_STATES
        and isinstance(record.get("reviewer"), str)
        and bool(record["reviewer"].strip())
        and isinstance(record.get("review_date"), str)
        and bool(record["review_date"].strip())
        and isinstance(record.get("permission_evidence"), str)
        and bool(record["permission_evidence"].strip())
    )


def load_registry(path: str | Path) -> list[dict[str, Any]]:
    """Load and validate the versioned JSON document registry."""
    source = Path(path)
    payload = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schema_version") != "1.0":
        raise ValueError("Registry must be a schema_version 1.0 JSON object.")
    if "documents" not in payload:
        raise ValueError("Registry is missing the documents collection.")
    return validate_registry(payload["documents"])


def save_registry(records: list[dict[str, Any]], path: str | Path) -> None:
    """Validate and atomically persist registry records using schema version 1.0."""
    validated = validate_registry(records)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    payload = {"schema_version": "1.0", "documents": validated}
    try:
        with temporary.open("w", encoding="utf-8", newline="\n") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            temporary.unlink()


def get_registry_record(path: str | Path, document_id: str) -> dict[str, Any]:
    """Return one validated record by its stable document ID."""
    for record in load_registry(path):
        if record["document_id"] == document_id:
            return record
    raise KeyError(f"Document ID not found in registry: {document_id}")
