# RAG Foundation 1.14 — Retrieval Quality Evaluation

## Purpose
Adds deterministic, offline evaluation of document-level retrieval against a human-labeled query benchmark. It does not change indexing, ranking, embeddings, or source eligibility.

## Metrics
- **Precision@K:** relevant unique documents in the first K ranks divided by K. K remains the denominator when fewer than K documents are returned.
- **Recall@K:** relevant unique documents in the first K ranks divided by the number of known relevant documents.
- **MRR:** reciprocal rank of the first relevant document in the returned ranking.
- **NDCG@K:** normalized discounted cumulative gain using supplied relevance grades. A list of relevant IDs uses binary relevance.
- Repeated chunks from one document count once, at the first occurrence.

## Benchmark format
Each record contains a natural-language query and either a relevant_document_ids list or a relevance_grades mapping from document IDs to non-negative numeric grades. At least one positive grade is required. Labels must be assigned by qualified human reviewers, not generated from the retriever's own results.

## Usage
```python
from rag.evaluation import evaluate_retrieval_benchmark

benchmark = [
    {"query": "Which communities need flood evacuation support?",
     "relevant_document_ids": ["ndma-evacuation-guidance", "kp-flood-plan"]},
    {"query": "How can flood-affected households access health services?",
     "relevance_grades": {"health-emergency-plan": 3, "community-clinic-guidance": 2}},
]
report = evaluate_retrieval_benchmark(pipeline.retriever, benchmark, k=5)
print(report["metrics"])
```

## Interpretation and governance
- Results describe only the supplied labeled benchmark; they do not establish general reliability or operational readiness.
- Include queries covering preparedness, exposure, evacuation, health, livelihoods, vulnerable groups, infrastructure, and recovery.
- Keep a held-out query set when tuning parameters to reduce overfitting.
- Review false positives and false negatives with domain experts.
- Scores cannot validate source authenticity, currency, or reuse permissions.
- The registry eligibility gate remains mandatory. The NDMA report with unknown reuse status remains ineligible and must not be indexed.
- Evaluation makes no Groq calls, external requests, or model downloads.

## Tests
Tests cover perfect and imperfect rankings, duplicate chunk collapse, graded NDCG, invalid grades and K, benchmark aggregation, and malformed input.
