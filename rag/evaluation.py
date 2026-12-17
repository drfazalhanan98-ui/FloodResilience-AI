"""Offline, document-level retrieval evaluation metrics and benchmark runner."""
from __future__ import annotations
import math
from collections.abc import Mapping, Sequence
from numbers import Real
from typing import Any

def _unique_document_ids(values: Sequence[str]) -> list[str]:
    """Collapse repeated chunks from the same document, preserving first rank."""
    seen: set[str] = set()
    unique: list[str] = []
    for value in values:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Retrieved document IDs must be non-empty strings.")
        if value not in seen:
            seen.add(value)
            unique.append(value)
    return unique

def evaluate_ranked_results(retrieved_document_ids: Sequence[str], relevance_grades: Mapping[str, int | float], *, k: int = 5) -> dict[str, float | int]:
    """Calculate Precision@K, Recall@K, MRR, and graded NDCG@K."""
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer.")
    if not isinstance(relevance_grades, Mapping):
        raise TypeError("relevance_grades must be a mapping of document IDs to grades.")
    grades: dict[str, float] = {}
    for document_id, grade in relevance_grades.items():
        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Relevant document IDs must be non-empty strings.")
        if isinstance(grade, bool) or not isinstance(grade, Real):
            raise TypeError("Relevance grades must be finite non-negative numbers.")
        if not math.isfinite(float(grade)) or grade < 0:
            raise ValueError("Relevance grades must be finite non-negative numbers.")
        if grade > 0:
            grades[document_id] = float(grade)
    if not grades:
        raise ValueError("At least one document must have a positive relevance grade.")
    ranked = _unique_document_ids(retrieved_document_ids)
    top = ranked[:k]
    hits = sum(1 for document_id in top if document_id in grades)
    first_rank = next((rank for rank, doc_id in enumerate(ranked, 1) if doc_id in grades), None)
    dcg = sum((2 ** grades[doc_id] - 1) / math.log2(rank + 1)
              for rank, doc_id in enumerate(top, 1) if doc_id in grades)
    ideal = sorted(grades.values(), reverse=True)[:k]
    idcg = sum((2 ** grade - 1) / math.log2(rank + 1) for rank, grade in enumerate(ideal, 1))
    return {
        "precision_at_k": hits / k,
        "recall_at_k": hits / len(grades),
        "mrr": 1.0 / first_rank if first_rank else 0.0,
        "ndcg_at_k": dcg / idcg if idcg else 0.0,
        "relevant_retrieved_at_k": hits,
        "relevant_document_count": len(grades),
        "retrieved_document_count": len(top),
    }

def evaluate_retrieval_benchmark(retriever: Any, benchmark: Sequence[Mapping[str, Any]], *, k: int = 5) -> dict[str, Any]:
    """Run a labeled query benchmark and return per-query and macro-average metrics."""
    if not hasattr(retriever, "retrieve"):
        raise TypeError("retriever must provide a retrieve(query, top_k=...) method.")
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer.")
    if not isinstance(benchmark, Sequence) or isinstance(benchmark, (str, bytes)):
        raise TypeError("benchmark must be a sequence of query records.")
    if not benchmark:
        raise ValueError("benchmark must contain at least one query.")
    results: list[dict[str, Any]] = []
    metric_names = ("precision_at_k", "recall_at_k", "mrr", "ndcg_at_k")
    for index, item in enumerate(benchmark):
        if not isinstance(item, Mapping):
            raise TypeError("Each benchmark item must be a mapping.")
        query = item.get("query")
        if not isinstance(query, str) or not query.strip():
            raise ValueError(f"Benchmark query {index + 1} must be non-empty.")
        if "relevance_grades" in item:
            grades = item["relevance_grades"]
        else:
            relevant_ids = item.get("relevant_document_ids")
            if not isinstance(relevant_ids, Sequence) or isinstance(relevant_ids, (str, bytes)):
                raise ValueError(f"Benchmark query {index + 1} needs relevant_document_ids or relevance_grades.")
            grades = {doc_id: 1 for doc_id in relevant_ids}
        retrieved = retriever.retrieve(query.strip(), top_k=k)
        ids = []
        for result in retrieved:
            document_id = getattr(getattr(result, "chunk", None), "document_id", None)
            if document_id is None:
                raise TypeError("Retriever results must expose chunk.document_id.")
            ids.append(document_id)
        metrics = evaluate_ranked_results(ids, grades, k=k)
        results.append({"query": query.strip(), "retrieved_document_ids": _unique_document_ids(ids)[:k], **metrics})
    averages = {name: sum(float(row[name]) for row in results) / len(results) for name in metric_names}
    return {"k": k, "query_count": len(results), "metrics": averages, "queries": results}
