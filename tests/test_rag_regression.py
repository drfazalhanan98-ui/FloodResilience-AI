"""Tests for benchmark-matched retrieval regression gates."""
import pytest

from rag.regression import compare_retrieval_reports


def report(*, fingerprint="a" * 64, status="human_reviewed", k=5,
           precision=0.90, recall=0.80, mrr=0.85, ndcg=0.88):
    return {
        "k": k,
        "benchmark": {
            "benchmark_id": "flood-kp",
            "benchmark_version": "1.0.0",
            "schema_version": "1.0",
            "fingerprint_sha256": fingerprint,
            "labeling_status": status,
        },
        "metrics": {
            "precision_at_k": precision,
            "recall_at_k": recall,
            "mrr": mrr,
            "ndcg_at_k": ndcg,
        },
    }


def test_identical_reports_pass_regression_gate():
    result = compare_retrieval_reports(report(), report())
    assert result["passed"] is True
    assert result["failures"] == []
    assert result["metrics"]["precision_at_k"]["delta"] == 0.0


def test_small_metric_drop_within_tolerance_passes():
    result = compare_retrieval_reports(
        report(), report(precision=0.885), max_metric_drop=0.02
    )
    assert result["passed"] is True


def test_metric_drop_beyond_tolerance_fails_with_explanation():
    result = compare_retrieval_reports(
        report(), report(recall=0.70), max_metric_drop=0.02
    )
    assert result["passed"] is False
    assert any("recall_at_k" in failure for failure in result["failures"])


@pytest.mark.parametrize(
    "candidate, message",
    [
        (report(fingerprint="b" * 64), "different benchmark fingerprint"),
        (report(k=10), "different K"),
        (report(status="synthetic_test_fixture"), "different benchmark labeling statuses"),
    ],
)
def test_incomparable_reports_are_rejected(candidate, message):
    with pytest.raises(ValueError, match=message):
        compare_retrieval_reports(report(), candidate)


def test_synthetic_benchmark_cannot_pass_human_reviewed_release_gate():
    with pytest.raises(ValueError, match="human_reviewed"):
        compare_retrieval_reports(
            report(status="synthetic_test_fixture"),
            report(status="synthetic_test_fixture"),
        )


def test_explicitly_disabling_human_review_requirement_allows_test_fixture():
    result = compare_retrieval_reports(
        report(status="synthetic_test_fixture"),
        report(status="synthetic_test_fixture"),
        require_human_reviewed=False,
    )
    assert result["passed"] is True


@pytest.mark.parametrize("tolerance", [-0.1, 1.1, float("nan"), True])
def test_invalid_tolerance_is_rejected(tolerance):
    with pytest.raises((ValueError, TypeError)):
        compare_retrieval_reports(report(), report(), max_metric_drop=tolerance)


def test_invalid_metric_value_is_rejected():
    candidate = report(precision=float("nan"))
    with pytest.raises(ValueError, match="finite and between"):
        compare_retrieval_reports(report(), candidate)


def test_different_benchmark_versions_are_rejected():
    candidate = report()
    candidate["benchmark"]["benchmark_version"] = "1.0.1"
    with pytest.raises(ValueError, match="different benchmark benchmark_version"):
        compare_retrieval_reports(report(), candidate)
