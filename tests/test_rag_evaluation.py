"""Deterministic tests for retrieval evaluation."""
import pytest
from rag.evaluation import evaluate_ranked_results, evaluate_retrieval_benchmark
from rag.schemas import RetrievedChunk, TextChunk


def test_perfect_binary_retrieval_metrics():
    metrics = evaluate_ranked_results(["a", "b"], {"a": 1, "b": 1}, k=2)
    assert metrics["precision_at_k"] == 1.0
    assert metrics["recall_at_k"] == 1.0
    assert metrics["mrr"] == 1.0
    assert metrics["ndcg_at_k"] == pytest.approx(1.0)


def test_missed_relevant_documents_reduce_metrics():
    metrics = evaluate_ranked_results(["noise", "a"], {"a": 1, "b": 1}, k=2)
    assert metrics["precision_at_k"] == 0.5
    assert metrics["recall_at_k"] == 0.5
    assert metrics["mrr"] == 0.5
    assert 0 < metrics["ndcg_at_k"] < 1


def test_repeated_chunks_from_same_document_count_once():
    metrics = evaluate_ranked_results(["a", "a", "b"], {"a": 1, "b": 1}, k=2)
    assert metrics["retrieved_document_count"] == 2
    assert metrics["relevant_retrieved_at_k"] == 2
    assert metrics["precision_at_k"] == 1.0


def test_graded_ndcg_rewards_better_order():
    best = evaluate_ranked_results(["high", "low"], {"high": 3, "low": 1}, k=2)
    reversed_order = evaluate_ranked_results(["low", "high"], {"high": 3, "low": 1}, k=2)
    assert best["ndcg_at_k"] == pytest.approx(1.0)
    assert reversed_order["ndcg_at_k"] < best["ndcg_at_k"]


@pytest.mark.parametrize("k", [0, -1, True, 1.5])
def test_invalid_k_rejected(k):
    with pytest.raises(ValueError, match="positive integer"):
        evaluate_ranked_results(["a"], {"a": 1}, k=k)


@pytest.mark.parametrize("grades", [{}, {"a": 0}, {"a": -1}, {"a": float("nan")}])
def test_invalid_grades_rejected(grades):
    with pytest.raises((ValueError, TypeError)):
        evaluate_ranked_results(["a"], grades)


def test_benchmark_runner_returns_query_metrics_and_macro_average():
    class FakeRetriever:
        def retrieve(self, query, *, top_k):
            ids = ["flood", "health"] if "flood" in query else ["health", "clinic"]
            return [
                RetrievedChunk(TextChunk(f"{doc}::chunk-0", doc, "fixture", {}), 1.0)
                for doc in ids[:top_k]
            ]

    report = evaluate_retrieval_benchmark(
        FakeRetriever(),
        [
            {"query": "flood preparedness", "relevant_document_ids": ["flood"]},
            {"query": "community health", "relevance_grades": {"health": 2, "clinic": 1}},
        ],
        k=2,
    )
    assert report["query_count"] == 2
    assert report["metrics"]["precision_at_k"] == pytest.approx(0.75)
    assert report["metrics"]["recall_at_k"] == pytest.approx(1.0)
    assert report["metrics"]["mrr"] == pytest.approx(1.0)
    assert len(report["queries"]) == 2


def test_benchmark_rejects_empty_or_unlabeled_input():
    class FakeRetriever:
        def retrieve(self, query, *, top_k):
            return []

    with pytest.raises(ValueError, match="at least one query"):
        evaluate_retrieval_benchmark(FakeRetriever(), [])
    with pytest.raises(ValueError, match="relevant_document_ids"):
        evaluate_retrieval_benchmark(FakeRetriever(), [{"query": "flood risk"}])


def test_benchmark_rejects_malformed_retriever_results():
    class BadRetriever:
        def retrieve(self, query, *, top_k):
            return [object()]

    with pytest.raises(TypeError, match="chunk.document_id"):
        evaluate_retrieval_benchmark(
            BadRetriever(),
            [{"query": "flood risk", "relevant_document_ids": ["a"]}],
        )
