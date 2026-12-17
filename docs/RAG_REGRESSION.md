# RAG Foundation 1.16 — Retrieval Regression Gates

## Purpose
Compare a baseline and candidate evaluation report to detect retrieval metric regressions before a change is accepted. The comparison is deliberately strict: both reports must use the same benchmark ID, version, schema, content fingerprint, labeling status, and K.

## Usage
```python
from rag.benchmark import load_benchmark, evaluate_versioned_benchmark
from rag.regression import compare_retrieval_reports

benchmark = load_benchmark("benchmarks/flood_resilience_demo_v1.json")
baseline = evaluate_versioned_benchmark(previous_pipeline.retriever, benchmark, k=5)
candidate = evaluate_versioned_benchmark(updated_pipeline.retriever, benchmark, k=5)

result = compare_retrieval_reports(
    baseline,
    candidate,
    max_metric_drop=0.02,
    require_human_reviewed=True,
)
if not result["passed"]:
    raise RuntimeError("Retrieval regression gate failed: " + "; ".join(result["failures"]))
```

## Gate policy
- Default maximum tolerated absolute drop is 0.02 (two percentage points) for each of Precision@K, Recall@K, MRR, and NDCG@K.
- The tolerance is configurable from 0.0 to 1.0 and is applied independently to each metric.
- Reports with different benchmark identity, content fingerprint, labeling status, or K are rejected as incomparable.
- A release comparison requires `labeling_status: human_reviewed` by default. Synthetic fixtures may be used for software tests only by explicitly setting `require_human_reviewed=False`; that does not make their results suitable for quality claims.
- The result records per-metric baseline, candidate, delta, minimum accepted value, and pass/fail status.

## Limitations and governance
This is a deterministic threshold check, not a statistical significance test. It does not calculate confidence intervals, prove that relevance labels are correct, validate source authenticity or reuse rights, or establish general retrieval reliability or operational readiness. Thresholds should be selected and approved by domain and technical reviewers. Keep benchmark labels independent of the retriever being evaluated.
