"""Integration tests for the retrieval-to-grounding RAG pipeline."""
import numpy as np
import pytest

from rag.pipeline import RAGPipeline
from rag.schemas import Document


class KeywordEmbedder:
    """Small deterministic test embedder; avoids model downloads and API calls."""

    def embed(self, texts):
        vectors = []
        for text in texts:
            value = text.lower()
            vectors.append([
                float("flood" in value or "river" in value),
                float("health" in value or "clinic" in value),
            ])
        return np.asarray(vectors, dtype=np.float32)


def eligible_metadata(**extra):
    return {
        "verification_status": "verified",
        "license_status": "open_access",
        "reviewer": "Test reviewer",
        "review_date": "2026-12-17",
        "permission_evidence": "Test fixture: permission recorded",
        "title": "Test resilience guidance",
        "issuing_organization": "Test institution",
        **extra,
    }


def test_pipeline_indexes_retrieves_and_builds_grounded_messages():
    pipeline = RAGPipeline(KeywordEmbedder())
    documents = [
        Document(
            "flood-guide",
            "Flood preparedness should include river monitoring and evacuation planning.",
            eligible_metadata(source_url="https://example.org/flood"),
        ),
        Document(
            "health-guide",
            "Community health resilience requires accessible clinics.",
            eligible_metadata(source_url="https://example.org/health"),
        ),
    ]

    indexed = pipeline.index_documents(documents, chunk_size=200, overlap=20)
    evidence = pipeline.retrieve_evidence("flood river preparedness", top_k=1)
    messages = pipeline.build_messages("How should communities prepare for floods?", top_k=1)

    assert indexed == 2
    assert pipeline.indexed_chunk_count == 2
    assert len(evidence) == 1
    assert evidence[0]["document_id"] == "flood-guide"
    assert evidence[0]["source"]["title"] == "Test resilience guidance"
    assert messages[0]["role"] == "system"
    assert "[E1]" in messages[0]["content"]
    assert "BEGIN UNTRUSTED RETRIEVED EVIDENCE JSON" in messages[1]["content"]
    assert "Flood preparedness" in messages[1]["content"]


def test_pipeline_fails_closed_for_ineligible_documents():
    pipeline = RAGPipeline(KeywordEmbedder())
    ineligible = Document(
        "unapproved-report",
        "Flood damage findings.",
        {
            **eligible_metadata(),
            "license_status": "unknown",
        },
    )

    with pytest.raises(ValueError, match="ineligible"):
        pipeline.index_documents([ineligible])

    assert pipeline.indexed_chunk_count == 0


def test_empty_index_produces_explicit_no_evidence_prompt():
    pipeline = RAGPipeline(KeywordEmbedder())
    messages = pipeline.build_messages("What does the knowledge base say?")

    assert pipeline.indexed_chunk_count == 0
    assert "no retrieved evidence" in messages[1]["content"].lower()
    assert "BEGIN UNTRUSTED RETRIEVED EVIDENCE JSON\n[]" in messages[1]["content"]


def test_pipeline_rejects_blank_question():
    pipeline = RAGPipeline(KeywordEmbedder())

    with pytest.raises(ValueError, match="non-empty"):
        pipeline.retrieve_evidence("   ")


def test_pipeline_respects_top_k():
    pipeline = RAGPipeline(KeywordEmbedder())
    documents = [
        Document(
            f"doc-{i}",
            f"Flood preparedness guidance item {i}.",
            eligible_metadata(),
        )
        for i in range(3)
    ]
    pipeline.index_documents(documents, chunk_size=200, overlap=10)

    assert len(pipeline.retrieve_evidence("flood", top_k=2)) == 2
