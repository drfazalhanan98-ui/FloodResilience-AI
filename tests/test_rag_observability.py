"""Tests for metadata-only RAG retrieval tracing."""
import numpy as np
import pytest

from rag.pipeline import RAGPipeline
from rag.schemas import Document


class KeywordEmbedder:
    def embed(self, texts):
        return np.asarray(
            [[float("flood" in value.lower())] for value in texts],
            dtype=np.float32,
        )


def eligible_metadata():
    return {
        "verification_status": "verified",
        "license_status": "open_access",
        "reviewer": "Test reviewer",
        "review_date": "2026-12-17",
        "permission_evidence": "Test fixture permission",
        "title": "Flood guidance",
        "issuing_organization": "Test institution",
    }


def make_pipeline(trace_callback=None):
    pipeline = RAGPipeline(KeywordEmbedder(), trace_callback=trace_callback)
    pipeline.index_documents(
        [
            Document(
                "flood-document",
                "Flood preparedness includes river monitoring.",
                eligible_metadata(),
            )
        ],
        chunk_size=200,
        overlap=10,
    )
    return pipeline


def test_successful_retrieval_emits_metadata_only_trace():
    traces = []
    pipeline = make_pipeline(trace_callback=traces.append)

    evidence = pipeline.retrieve_evidence(
        "PRIVATE QUESTION: flood readiness", top_k=2
    )

    assert len(evidence) == 1
    assert len(traces) == 1
    trace = traces[0]
    assert trace.status == "success"
    assert trace.top_k == 2
    assert trace.indexed_chunk_count == 1
    assert trace.retrieved_chunk_count == 1
    assert trace.document_ids == ("flood-document",)
    assert trace.evidence_ids == (evidence[0]["evidence_id"],)
    assert trace.duration_ms >= 0
    assert trace.trace_id
    serialized = str(trace.to_dict())
    assert "PRIVATE QUESTION" not in serialized
    assert "Flood preparedness includes" not in serialized
    assert "source_url" not in serialized
    assert trace.started_at_utc.endswith("+00:00")


def test_failed_retrieval_emits_safe_failure_trace_and_reraises(monkeypatch):
    traces = []
    pipeline = make_pipeline(trace_callback=traces.append)

    def fail(*args, **kwargs):
        raise RuntimeError("sensitive failure details must not be logged")

    monkeypatch.setattr(pipeline.retriever, "retrieve", fail)

    with pytest.raises(RuntimeError, match="sensitive failure details"):
        pipeline.retrieve_evidence("private query", top_k=3)

    assert len(traces) == 1
    trace = traces[0]
    assert trace.status == "error"
    assert trace.error_type == "RuntimeError"
    assert trace.retrieved_chunk_count == 0
    assert trace.document_ids == ()
    assert trace.evidence_ids == ()
    serialized = str(trace.to_dict())
    assert "private query" not in serialized
    assert "sensitive failure details" not in serialized


def test_trace_callback_failure_does_not_break_retrieval():
    def broken_callback(_trace):
        raise RuntimeError("telemetry sink unavailable")

    pipeline = make_pipeline(trace_callback=broken_callback)

    evidence = pipeline.retrieve_evidence("flood readiness")

    assert len(evidence) == 1
    assert pipeline.last_trace is not None
    assert pipeline.last_trace.status == "success"


def test_blank_question_is_traced_as_failure_without_query_content():
    traces = []
    pipeline = make_pipeline(trace_callback=traces.append)

    with pytest.raises(ValueError, match="non-empty"):
        pipeline.retrieve_evidence("   ")

    assert len(traces) == 1
    assert traces[0].status == "error"
    assert traces[0].error_type == "ValueError"
