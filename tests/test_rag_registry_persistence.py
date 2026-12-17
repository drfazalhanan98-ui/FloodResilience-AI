"""Tests for RAG Foundation 1.3 indexing eligibility safeguards."""
import json

import numpy as np
import pytest

from rag.registry import is_retrieval_eligible, load_registry, validate_registry
from rag.retriever import RAGRetriever
from rag.schemas import Document, TextChunk
from rag.vector_store import NumpyVectorStore


def sample_record(**overrides):
    record = {
        "document_id": "pdma-kp-plan-2025",
        "title": "Provincial Disaster Management Plan",
        "issuing_organization": "PDMA Khyber Pakhtunkhwa",
        "publication_year": 2025,
        "source_url": "https://example.org/source.pdf",
        "document_type": "disaster_management_plan",
        "geographic_relevance": "Khyber Pakhtunkhwa, Pakistan",
        "language": "English",
        "license_status": "open_access",
        "verification_status": "verified",
        "reviewer": "subject_matter_reviewer",
        "review_date": "2026-12-17",
        "permission_evidence": "Official licence statement recorded at source URL.",
    }
    record.update(overrides)
    return record


class KeywordEmbedder:
    def embed(self, texts):
        return np.asarray(
            [[float("flood" in text.lower()), float("health" in text.lower())]
             for text in texts],
            dtype=np.float32,
        )


def test_registry_validates_records_and_rejects_duplicate_ids():
    assert validate_registry([sample_record()])[0]["document_id"] == "pdma-kp-plan-2025"
    with pytest.raises(ValueError, match="Duplicate"):
        validate_registry([sample_record(), sample_record()])


def test_registry_rejects_invalid_status_and_missing_fields():
    with pytest.raises(ValueError, match="verification_status"):
        validate_registry([sample_record(verification_status="approved-ish")])
    record = sample_record()
    del record["license_status"]
    with pytest.raises(ValueError, match="missing fields"):
        validate_registry([record])


def test_only_audited_verified_and_permitted_sources_are_eligible():
    assert is_retrieval_eligible(sample_record())
    assert not is_retrieval_eligible(sample_record(verification_status="reviewed"))
    assert not is_retrieval_eligible(sample_record(license_status="unknown"))
    assert not is_retrieval_eligible(sample_record(verification_status="restricted"))
    assert not is_retrieval_eligible(sample_record(permission_evidence=""))
    assert not is_retrieval_eligible(sample_record(reviewer=""))


def test_current_ndma_record_remains_ineligible():
    current = sample_record(
        verification_status="reviewed",
        license_status="unknown",
        permission_evidence="",
    )
    assert not is_retrieval_eligible(current)


def test_load_empty_registry(tmp_path):
    path = tmp_path / "registry.json"
    path.write_text(json.dumps({"schema_version": "1.0", "documents": []}), encoding="utf-8")
    assert load_registry(path) == []


def test_vector_store_round_trip_preserves_vectors_and_provenance(tmp_path):
    store = NumpyVectorStore()
    chunks = [
        TextChunk("doc-a::chunk-0", "doc-a", "Flood preparedness guidance.", {
            "title": "Flood Plan", "page_number": 4, "verification_status": "verified"
        }),
        TextChunk("doc-b::chunk-0", "doc-b", "Health service continuity.", {
            "title": "Health Plan", "page_number": 2
        }),
    ]
    store.add(chunks, np.asarray([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32))
    target = tmp_path / "index.npz"
    store.save(target)

    restored = NumpyVectorStore.load(target)
    assert restored.size == 2
    result = restored.search(np.asarray([0.9, 0.1]), top_k=1)
    assert result[0].chunk.chunk_id == "doc-a::chunk-0"
    assert result[0].chunk.metadata["page_number"] == 4
    assert result[0].chunk.metadata["verification_status"] == "verified"


def test_vector_store_load_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        NumpyVectorStore.load(tmp_path / "missing.npz")


def test_retriever_refuses_unverified_or_unknown_rights_before_embedding():
    retriever = RAGRetriever(KeywordEmbedder())
    unverified = Document("draft", "Flood preparedness.", {
        "verification_status": "unverified", "license_status": "unknown"
    })
    with pytest.raises(ValueError, match="ineligible"):
        retriever.index_documents([unverified])
    assert retriever.indexed_chunk_count == 0


def test_retriever_indexes_only_audited_eligible_documents():
    retriever = RAGRetriever(KeywordEmbedder())
    approved = Document("approved", "Flood preparedness guidance.", sample_record())
    assert retriever.index_documents([approved], chunk_size=500, overlap=30) == 1
    assert retriever.indexed_chunk_count == 1
    assert retriever.retrieve("flood")[0].chunk.document_id == "approved"


def test_retriever_rejects_missing_permission_evidence():
    retriever = RAGRetriever(KeywordEmbedder())
    incomplete = Document("incomplete", "Flood preparedness.", sample_record(permission_evidence=""))
    with pytest.raises(ValueError, match="ineligible"):
        retriever.index_documents([incomplete])
    assert retriever.indexed_chunk_count == 0
