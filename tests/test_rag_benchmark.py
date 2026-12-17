"""Tests for versioned retrieval benchmark validation and reporting."""
import json

import pytest

from rag.benchmark import (
    benchmark_fingerprint,
    evaluate_versioned_benchmark,
    load_benchmark,
    save_benchmark,
    validate_benchmark,
)
from rag.schemas import RetrievedChunk, TextChunk


def fixture_benchmark():
    return {
        "schema_version": "1.0",
        "benchmark_id": "flood-resilience-demo",
        "benchmark_version": "1.0.0",
        "title": "Flood resilience synthetic retrieval fixture",
        "description": "Synthetic labels for software tests only; not expert-reviewed.",
        "labeling_status": "synthetic_test_fixture",
        "queries": [
            {
                "query_id": "Q-001",
                "query": "flood preparedness guidance",
                "relevant_document_ids": ["demo-flood-plan"],
            },
            {
                "query_id": "Q-002",
                "query": "community health support",
                "relevance_grades": {"demo-health-plan": 2, "demo-clinic-guide": 1},
            },
        ],
    }


def test_benchmark_validation_accepts_synthetic_fixture():
    normalized = validate_benchmark(fixture_benchmark())
    assert normalized["benchmark_id"] == "flood-resilience-demo"
    assert len(normalized["queries"]) == 2


def test_human_reviewed_benchmark_requires_reviewer_role_and_date():
    benchmark = fixture_benchmark()
    benchmark["labeling_status"] = "human_reviewed"
    with pytest.raises(ValueError, match="reviewer_role"):
        validate_benchmark(benchmark)
    benchmark["reviewer_role"] = "disaster-management subject-matter reviewer"
    benchmark["reviewed_on"] = "2026-12-17"
    assert validate_benchmark(benchmark)["reviewed_on"] == "2026-12-17"


@pytest.mark.parametrize(
    "mutation, message",
    [
        (lambda b: b.update({"schema_version": "9.0"}), "Unsupported benchmark schema"),
        (lambda b: b.update({"benchmark_version": "1.0"}), "MAJOR.MINOR.PATCH"),
        (lambda b: b["queries"].append(dict(b["queries"][0])), "Duplicate query_id"),
        (lambda b: b["queries"][0].update({"relevance_grades": {"x": 1}}), "exactly one"),
        (lambda b: b["queries"][0].update({"relevant_document_ids": ["x", "x"]}), "duplicate relevant"),
        (lambda b: b.update({"labeling_status": "verified_by_ai"}), "labeling_status"),
    ],
)
def test_invalid_benchmark_metadata_and_labels_are_rejected(mutation, message):
    benchmark = fixture_benchmark()
    mutation(benchmark)
    with pytest.raises((ValueError, TypeError), match=message):
        validate_benchmark(benchmark)


def test_benchmark_fingerprint_is_stable_and_sensitive_to_content():
    first = fixture_benchmark()
    second = fixture_benchmark()
    second["queries"][0] = dict(reversed(list(second["queries"][0].items())))
    assert benchmark_fingerprint(first) == benchmark_fingerprint(second)
    second["benchmark_version"] = "1.0.1"
    assert benchmark_fingerprint(first) != benchmark_fingerprint(second)


def test_save_and_load_benchmark_round_trip(tmp_path):
    path = tmp_path / "benchmarks" / "demo.json"
    benchmark = fixture_benchmark()
    fingerprint = save_benchmark(benchmark, path)
    loaded = load_benchmark(path)
    assert loaded == validate_benchmark(benchmark)
    assert benchmark_fingerprint(loaded) == fingerprint
    assert json.loads(path.read_text(encoding="utf-8"))["benchmark_id"] == "flood-resilience-demo"


def test_load_rejects_invalid_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid benchmark JSON"):
        load_benchmark(path)


def test_versioned_evaluation_report_records_dataset_identity():
    class FakeRetriever:
        def retrieve(self, query, *, top_k):
            doc_id = "demo-flood-plan" if "flood" in query else "demo-health-plan"
            return [RetrievedChunk(TextChunk(f"{doc_id}::chunk-0", doc_id, "fixture", {}), 1.0)]

    report = evaluate_versioned_benchmark(FakeRetriever(), fixture_benchmark(), k=1)
    assert report["benchmark"]["benchmark_id"] == "flood-resilience-demo"
    assert report["benchmark"]["benchmark_version"] == "1.0.0"
    assert len(report["benchmark"]["fingerprint_sha256"]) == 64
    assert report["queries"][0]["query_id"] == "Q-001"
    assert report["metrics"]["precision_at_k"] == 1.0
    assert "do not establish general retrieval reliability" in report["interpretation"]
