"""Versioned, provenance-aware retrieval benchmark datasets."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path
from collections.abc import Mapping, Sequence
from typing import Any

from rag.evaluation import evaluate_retrieval_benchmark

SCHEMA_VERSION = "1.0"
_ALLOWED_LABELING_STATUSES = {"human_reviewed", "synthetic_test_fixture", "draft"}


def validate_benchmark(benchmark: Mapping[str, Any]) -> dict[str, Any]:
    """Validate and return a normalized copy of a versioned benchmark."""
    if not isinstance(benchmark, Mapping):
        raise TypeError("benchmark must be a mapping.")
    required = ("schema_version", "benchmark_id", "benchmark_version", "title",
                "description", "labeling_status", "queries")
    missing = [field for field in required if field not in benchmark]
    if missing:
        raise ValueError(f"Benchmark is missing required fields: {', '.join(missing)}.")
    if benchmark["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"Unsupported benchmark schema_version; expected {SCHEMA_VERSION}.")
    for field in ("benchmark_id", "benchmark_version", "title", "description"):
        if not isinstance(benchmark[field], str) or not benchmark[field].strip():
            raise ValueError(f"{field} must be a non-empty string.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", benchmark["benchmark_id"]):
        raise ValueError("benchmark_id may contain only letters, numbers, dots, underscores, and hyphens.")
    if not re.fullmatch(r"\d+\.\d+\.\d+", benchmark["benchmark_version"]):
        raise ValueError("benchmark_version must use MAJOR.MINOR.PATCH format.")
    status = benchmark["labeling_status"]
    if not isinstance(status, str) or status not in _ALLOWED_LABELING_STATUSES:
        raise ValueError(f"labeling_status must be one of {sorted(_ALLOWED_LABELING_STATUSES)}.")
    if status == "human_reviewed":
        if not isinstance(benchmark.get("reviewer_role"), str) or not benchmark["reviewer_role"].strip():
            raise ValueError("Human-reviewed benchmarks require reviewer_role.")
        reviewed_on = benchmark.get("reviewed_on")
        if not isinstance(reviewed_on, str):
            raise ValueError("Human-reviewed benchmarks require reviewed_on in YYYY-MM-DD format.")
        try:
            date.fromisoformat(reviewed_on)
        except ValueError as exc:
            raise ValueError("reviewed_on must use YYYY-MM-DD format.") from exc

    queries = benchmark["queries"]
    if not isinstance(queries, Sequence) or isinstance(queries, (str, bytes)) or not queries:
        raise ValueError("queries must be a non-empty list.")
    seen_ids: set[str] = set()
    normalized_queries: list[dict[str, Any]] = []
    for index, item in enumerate(queries, 1):
        if not isinstance(item, Mapping):
            raise TypeError(f"Query record {index} must be a mapping.")
        query_id = item.get("query_id")
        query = item.get("query")
        if not isinstance(query_id, str) or not query_id.strip():
            raise ValueError(f"Query record {index} requires a non-empty query_id.")
        query_id = query_id.strip()
        if query_id in seen_ids:
            raise ValueError(f"Duplicate query_id: {query_id}.")
        seen_ids.add(query_id)
        if not isinstance(query, str) or not query.strip():
            raise ValueError(f"Query {query_id} requires non-empty query text.")
        has_ids = "relevant_document_ids" in item
        has_grades = "relevance_grades" in item
        if has_ids == has_grades:
            raise ValueError(f"Query {query_id} must contain exactly one relevance-label field.")
        if has_ids:
            ids = item["relevant_document_ids"]
            if not isinstance(ids, Sequence) or isinstance(ids, (str, bytes)) or not ids:
                raise ValueError(f"Query {query_id} relevant_document_ids must be a non-empty list.")
            if any(not isinstance(doc_id, str) or not doc_id.strip() for doc_id in ids):
                raise ValueError(f"Query {query_id} document IDs must be non-empty strings.")
            if len(set(ids)) != len(ids):
                raise ValueError(f"Query {query_id} contains duplicate relevant document IDs.")
            normalized_queries.append({"query_id": query_id, "query": query.strip(),
                                       "relevant_document_ids": list(ids)})
        else:
            grades = item["relevance_grades"]
            if not isinstance(grades, Mapping) or not grades:
                raise ValueError(f"Query {query_id} relevance_grades must be a non-empty mapping.")
            # Reuse the metric validator for grade type, range, and positive-grade checks.
            from rag.evaluation import evaluate_ranked_results
            evaluate_ranked_results([], grades, k=1)
            normalized_queries.append({"query_id": query_id, "query": query.strip(),
                                       "relevance_grades": dict(grades)})
    normalized = dict(benchmark)
    normalized["queries"] = normalized_queries
    return normalized


def benchmark_fingerprint(benchmark: Mapping[str, Any]) -> str:
    """Return a stable SHA-256 digest of the validated benchmark content."""
    normalized = validate_benchmark(benchmark)
    canonical = json.dumps(normalized, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def save_benchmark(benchmark: Mapping[str, Any], path: str | Path) -> str:
    """Validate and save a benchmark as UTF-8 JSON; return its content fingerprint."""
    normalized = validate_benchmark(benchmark)
    fingerprint = benchmark_fingerprint(normalized)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_text(json.dumps(normalized, ensure_ascii=False, indent=2,
                                    sort_keys=True, allow_nan=False) + "\n",
                          encoding="utf-8")
    temporary.replace(destination)
    return fingerprint


def load_benchmark(path: str | Path) -> dict[str, Any]:
    """Load and validate a versioned benchmark JSON file."""
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid benchmark JSON: {source}") from exc
    return validate_benchmark(payload)


def evaluate_versioned_benchmark(retriever: Any, benchmark: Mapping[str, Any],
                                 *, k: int = 5) -> dict[str, Any]:
    """Evaluate a versioned benchmark and attach traceable dataset metadata."""
    normalized = validate_benchmark(benchmark)
    report = evaluate_retrieval_benchmark(retriever, normalized["queries"], k=k)
    report["benchmark"] = {
        "benchmark_id": normalized["benchmark_id"],
        "benchmark_version": normalized["benchmark_version"],
        "schema_version": normalized["schema_version"],
        "labeling_status": normalized["labeling_status"],
        "fingerprint_sha256": benchmark_fingerprint(normalized),
    }
    report["interpretation"] = (
        "Scores apply only to this benchmark version and its supplied relevance labels. "
        "They do not establish general retrieval reliability, source authenticity, "
        "document currency, reuse rights, or operational readiness."
    )
    report["queries"] = [
        {"query_id": query["query_id"], **result}
        for query, result in zip(normalized["queries"], report["queries"], strict=True)
    ]
    return report
