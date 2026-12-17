"""Tests for document deduplication and controlled version replacement."""
import numpy as np
import pytest

from rag.pipeline import RAGPipeline
from rag.schemas import Document


class KeywordEmbedder:
    model_identity = {
        "provider": "tests",
        "model": "dedup-keyword",
        "revision": "1",
    }

    def embed(self, texts):
        return np.asarray(
            [
                [
                    float("flood" in text.lower() or "river" in text.lower()),
                    float("health" in text.lower() or "clinic" in text.lower()),
                ]
                for text in texts
            ],
            dtype=np.float32,
        )


def approved_metadata(**extra):
    return {
        "verification_status": "verified",
        "license_status": "open_access",
        "reviewer": "Test reviewer",
        "review_date": "2026-12-17",
        "permission_evidence": "Test fixture permission evidence",
        "source_version": "1.0",
        "title": "Flood resilience guidance",
        **extra,
    }


def test_identical_document_is_idempotent_even_with_whitespace_changes():
    pipeline = RAGPipeline(KeywordEmbedder())
    first = Document("guide-001", "Flood preparedness protects communities.", approved_metadata())
    repeated = Document("guide-001", "  Flood   preparedness protects communities.  ", approved_metadata())

    assert pipeline.index_documents([first]) == 1
    assert pipeline.index_documents([repeated]) == 0
    assert pipeline.indexed_chunk_count == 1


def test_identical_content_under_another_id_is_rejected():
    pipeline = RAGPipeline(KeywordEmbedder())
    first = Document("guide-001", "Flood preparedness protects communities.", approved_metadata())
    duplicate = Document("renamed-copy", "Flood preparedness protects communities.", approved_metadata())

    pipeline.index_documents([first])
    with pytest.raises(ValueError, match="Duplicate content detected"):
        pipeline.index_documents([duplicate])
    assert pipeline.indexed_chunk_count == 1


def test_changed_content_under_same_id_requires_controlled_replacement():
    pipeline = RAGPipeline(KeywordEmbedder())
    original = Document("guide-001", "Flood preparedness protects communities.", approved_metadata())
    updated = Document("guide-001", "Flood and river preparedness protects communities.", approved_metadata(source_version="1.1"))

    pipeline.index_documents([original])
    with pytest.raises(ValueError, match="replace_document"):
        pipeline.index_documents([updated])

    replaced = pipeline.retriever.replace_document(updated)
    assert replaced == 1
    assert pipeline.indexed_chunk_count == 1
    assert pipeline.retriever.store.document_metadata["guide-001"]["source_version"] == "1.1"


def test_replacement_requires_a_new_curator_recorded_version():
    pipeline = RAGPipeline(KeywordEmbedder())
    original = Document("guide-001", "Flood preparedness protects communities.", approved_metadata())
    changed_same_version = Document("guide-001", "Updated flood preparedness guidance.", approved_metadata())

    pipeline.index_documents([original])
    with pytest.raises(ValueError, match="new source_version"):
        pipeline.retriever.replace_document(changed_same_version)
    assert pipeline.indexed_chunk_count == 1


def test_replacement_rejects_ineligible_source_and_preserves_previous_version():
    pipeline = RAGPipeline(KeywordEmbedder())
    original = Document("guide-001", "Flood preparedness protects communities.", approved_metadata())
    restricted = Document(
        "guide-001",
        "New restricted flood guidance.",
        approved_metadata(source_version="2.0", license_status="unknown"),
    )

    pipeline.index_documents([original])
    with pytest.raises(ValueError, match="ineligible"):
        pipeline.retriever.replace_document(restricted)

    assert pipeline.retriever.store.document_metadata["guide-001"]["source_version"] == "1.0"
    assert pipeline.indexed_chunk_count == 1


def test_replacement_with_duplicate_content_from_another_document_is_rejected():
    pipeline = RAGPipeline(KeywordEmbedder())
    first = Document("guide-001", "Flood preparedness protects communities.", approved_metadata())
    second = Document("guide-002", "Health clinics need continuity plans.", approved_metadata())

    pipeline.index_documents([first, second])
    duplicate = Document("guide-001", "Health clinics need continuity plans.", approved_metadata(source_version="2.0"))
    with pytest.raises(ValueError, match="duplicates the indexed document"):
        pipeline.retriever.replace_document(duplicate)

    assert pipeline.retriever.store.document_metadata["guide-001"]["source_version"] == "1.0"
    assert pipeline.indexed_chunk_count == 2


def test_deduplication_fingerprint_survives_index_persistence(tmp_path):
    pipeline = RAGPipeline(KeywordEmbedder())
    document = Document("guide-001", "Flood preparedness protects communities.", approved_metadata())
    pipeline.index_documents([document])
    path = tmp_path / "dedup-index.npz"
    pipeline.save_index(path)

    restored = RAGPipeline.load_index(path, KeywordEmbedder())
    assert restored.index_documents([document]) == 0
    assert restored.indexed_chunk_count == 1
