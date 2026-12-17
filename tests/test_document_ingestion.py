"""Tests for controlled document ingestion and provenance."""
from pathlib import Path

import pytest

from rag.ingestion import ingest_registered_document, sha256_file


def approved_record(**overrides):
    record = {
        "document_id": "NDMA-REPORT-001",
        "title": "Disaster Resilience Assessment",
        "issuing_organization": "National Disaster Management Authority",
        "publication_year": None,
        "source_url": "https://example.org/report.pdf",
        "document_type": "assessment report",
        "geographic_relevance": "Pakistan",
        "language": "English",
        "license_status": "open_access",
        "verification_status": "verified",
        "reviewer": "test reviewer",
        "review_date": "2026-12-17",
        "permission_evidence": "Test fixture: approved open-access source.",
        "version": "1.2",
    }
    record.update(overrides)
    return record


def test_ingestion_preserves_provenance_and_checksum(tmp_path: Path):
    source = tmp_path / "resilience.md"
    source.write_text("# Resilience\nFlood preparedness protects communities.", encoding="utf-8")
    document = ingest_registered_document(source, approved_record())[0]

    assert document.document_id == "NDMA-REPORT-001"
    assert document.metadata["source_sha256"] == sha256_file(source)
    assert len(document.metadata["source_sha256"]) == 64
    assert document.metadata["source_size_bytes"] == source.stat().st_size
    assert document.metadata["source_version"] == "1.2"
    assert document.metadata["verification_status"] == "verified"
    assert document.metadata["permission_evidence"]
    assert document.metadata["ingestion_status"] == "extracted"
    assert document.metadata["source_file"] == "resilience.md"


def test_ingestion_fails_closed_for_unapproved_source(tmp_path: Path):
    source = tmp_path / "restricted.txt"
    source.write_text("Restricted source text.", encoding="utf-8")
    with pytest.raises(ValueError, match="ineligible"):
        ingest_registered_document(source, approved_record(license_status="unknown"))


def test_ingestion_requires_reviewer_and_permission_evidence(tmp_path: Path):
    source = tmp_path / "report.txt"
    source.write_text("Report text.", encoding="utf-8")
    for field in ("reviewer", "permission_evidence", "review_date"):
        record = approved_record()
        record.pop(field)
        with pytest.raises(ValueError, match="ineligible"):
            ingest_registered_document(source, record)


def test_ingestion_rejects_unsupported_format(tmp_path: Path):
    source = tmp_path / "report.docx"
    source.write_text("Not a supported format.", encoding="utf-8")
    with pytest.raises(ValueError, match="Supported ingestion formats"):
        ingest_registered_document(source, approved_record())


def test_ingestion_reports_missing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError, match="does not exist"):
        ingest_registered_document(tmp_path / "missing.pdf", approved_record())


def test_checksum_changes_when_source_changes(tmp_path: Path):
    source = tmp_path / "source.txt"
    source.write_text("Version one.", encoding="utf-8")
    first = sha256_file(source)
    source.write_text("Version two.", encoding="utf-8")
    assert first != sha256_file(source)
