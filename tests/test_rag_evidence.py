"""Tests for normalized, provenance-aware retrieval evidence."""
import math

import pytest

from rag.evidence import build_evidence_records
from rag.schemas import RetrievedChunk, TextChunk


def make_result(metadata=None, score=0.91, chunk_id="doc-1::chunk-0"):
    chunk = TextChunk(
        chunk_id=chunk_id,
        document_id="doc-1",
        text="Flood preparedness requires inclusive community planning.",
        metadata=metadata or {},
    )
    return RetrievedChunk(chunk=chunk, score=score)


def test_evidence_record_preserves_source_and_chunk_provenance():
    result = make_result({
        "title": "Flood Preparedness Guide",
        "issuing_organization": "NDMA",
        "source_url": "https://example.org/report.pdf",
        "source_sha256": "abc123",
        "page_number": 4,
        "verification_status": "verified",
        "license_status": "open_access",
        "chunk_index": 0,
        "chunk_start_char": 0,
        "chunk_end_char": 58,
    })

    evidence = build_evidence_records([result])[0]

    assert evidence["evidence_id"] == "doc-1::chunk-0"
    assert evidence["document_id"] == "doc-1"
    assert evidence["text"] == result.chunk.text
    assert evidence["similarity_score"] == pytest.approx(0.91)
    assert evidence["source"]["title"] == "Flood Preparedness Guide"
    assert evidence["source"]["page_number"] == 4
    assert evidence["source"]["source_sha256"] == "abc123"


def test_missing_source_metadata_is_not_invented():
    evidence = build_evidence_records([make_result()])[0]

    assert evidence["source"] == {}
    assert "source_url" not in evidence["source"]
    assert "page_number" not in evidence["source"]


def test_evidence_records_reject_duplicate_chunk_ids():
    with pytest.raises(ValueError, match="Duplicate"):
        build_evidence_records([make_result(), make_result()])


@pytest.mark.parametrize("score", [float("nan"), float("inf"), float("-inf")])
def test_evidence_records_reject_non_finite_scores(score):
    with pytest.raises(ValueError, match="non-finite"):
        build_evidence_records([make_result(score=score)])


def test_evidence_records_reject_wrong_result_type():
    with pytest.raises(TypeError, match="RetrievedChunk"):
        build_evidence_records([{"chunk": "not-a-chunk"}])


def test_evidence_records_reject_empty_chunk_text():
    chunk = TextChunk("empty", "doc-1", "  ", {})
    with pytest.raises(ValueError, match="empty text"):
        build_evidence_records([RetrievedChunk(chunk, 0.5)])
