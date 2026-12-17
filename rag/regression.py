"""Benchmark-matched retrieval regression checks and release gates."""
from __future__ import annotations

import math
from collections.abc import Mapping
from numbers import Real
from typing import Any

_METRICS = ("precision_at_k", "recall_at_k", "mrr", "ndcg_at_k")


def _metric_value(report: Mapping[str, Any], name: str, label: str) -> float:
    metrics = report.get("metrics")
    if not isinstance(metrics, Mapping) or name not in metrics:
        raise ValueError(f"{label} report is missing metric: {name}.")
    value = metrics[name]
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{label} metric {name} must be numeric.")
    value = float(value)
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError(f"{label} metric {name} must be finite and between 0 and 1.")
    return value


def compare_retrieval_reports(
    baseline: Mapping[str, Any],
    candidate: Mapping[str, Any],
    *,
    max_metric_drop: float = 0.02,
    require_human_reviewed: bool = True,
) -> dict[str, Any]:
    """Compare two reports only when benchmark identity and K match.

    A metric passes when candidate >= baseline - max_metric_drop.
    This is a configurable regression guard, not a statistical significance test.
    """
    if not isinstance(baseline, Mapping) or not isinstance(candidate, Mapping):
        raise TypeError("baseline and candidate must be evaluation report mappings.")
    if isinstance(max_metric_drop, bool) or not isinstance(max_metric_drop, Real):
        raise TypeError("max_metric_drop must be a numeric value.")
    tolerance = float(max_metric_drop)
    if not math.isfinite(tolerance) or not 0.0 <= tolerance <= 1.0:
        raise ValueError("max_metric_drop must be finite and between 0 and 1.")
    baseline_identity = baseline.get("benchmark")
    candidate_identity = candidate.get("benchmark")
    if not isinstance(baseline_identity, Mapping) or not isinstance(candidate_identity, Mapping):
        raise ValueError("Both reports must contain benchmark identity metadata.")
    identity_fields = ("benchmark_id", "benchmark_version", "schema_version", "fingerprint_sha256")
    for field in identity_fields:
        left, right = baseline_identity.get(field), candidate_identity.get(field)
        if not isinstance(left, str) or not left.strip() or not isinstance(right, str) or not right.strip():
            raise ValueError(f"Both reports require non-empty benchmark {field}.")
        if left != right:
            raise ValueError(f"Reports use different benchmark {field}; comparison is not valid.")
    baseline_k, candidate_k = baseline.get("k"), candidate.get("k")
    if isinstance(baseline_k, bool) or not isinstance(baseline_k, int) or baseline_k <= 0:
        raise ValueError("Baseline report requires a positive integer k.")
    if isinstance(candidate_k, bool) or not isinstance(candidate_k, int) or candidate_k <= 0:
        raise ValueError("Candidate report requires a positive integer k.")
    if baseline_k != candidate_k:
        raise ValueError("Reports use different K values; comparison is not valid.")

    status = baseline_identity.get("labeling_status")
    if status != candidate_identity.get("labeling_status"):
        raise ValueError("Reports have different benchmark labeling statuses.")
    if require_human_reviewed and status != "human_reviewed":
        raise ValueError("Release gate requires a human_reviewed benchmark.")

    metric_results: dict[str, dict[str, float | bool]] = {}
    failures: list[str] = []
    for name in _METRICS:
        before = _metric_value(baseline, name, "Baseline")
        after = _metric_value(candidate, name, "Candidate")
        delta = after - before
        minimum = max(0.0, before - tolerance)
        passed = after + 1e-12 >= minimum
        metric_results[name] = {
            "baseline": before,
            "candidate": after,
            "delta": delta,
            "minimum_accepted": minimum,
            "passed": passed,
        }
        if not passed:
            failures.append(
                f"{name} fell from {before:.4f} to {after:.4f}; "
                f"minimum accepted is {minimum:.4f}."
            )

    return {
        "passed": not failures,
        "benchmark": dict(baseline_identity),
        "k": baseline_k,
        "max_metric_drop": tolerance,
        "human_reviewed_required": require_human_reviewed,
        "metrics": metric_results,
        "failures": failures,
        "interpretation": (
            "This deterministic threshold check detects configured metric regressions "
            "on one fixed benchmark. It is not a statistical significance test and "
            "does not establish general retrieval reliability or operational readiness."
        ),
    }
