# RAG Foundation 1.18 — Streamlit Evidence Integration

## What changed

The AI Resilience Advisor now exposes two explicitly distinguished modes:

1. **Evidence-grounded (verified knowledge base):** loads an existing persistent vector index, retrieves passages, sends those passages to the Groq grounding workflow, and displays the exact retrieved excerpts with source metadata.
2. **General AI planning (not source-grounded):** preserves the existing Groq planning workflow but labels its output as general AI guidance without retrieved source evidence.

The default selection is evidence-grounded mode. It does not silently fall back to general AI if the index is missing, invalid, empty, or incompatible.

## Index configuration

By default, the app looks for:

`knowledge_base/vector_index.npz`

A deployment may override this path using the Streamlit secret `RAG_INDEX_PATH` or environment variable `RAG_INDEX_PATH`.

The embedder defaults to `sentence-transformers/all-MiniLM-L6-v2` with revision `unspecified`. Deployments that built the index with a different identity must configure matching Streamlit secrets:

- `RAG_EMBEDDING_MODEL`
- `RAG_EMBEDDING_REVISION`

The exact provider/model/revision identity must match the identity stored in the index. The optional `requirements-rag.txt` dependencies must be installed in the deployment environment to use local semantic embeddings.

## Evidence presentation

For each retrieved passage, the advisor displays the evidence label, source title, issuing organization, available publication year/page/document type/geographic relevance, recorded verification and reuse status, source URL, and passage text. Evidence labels in the generated answer refer to the displayed passages. Similarity scores are intentionally not presented as confidence or probability.

If no passage is retrieved, the advisor abstains and displays an evidence-gap notice. If the index is absent or empty, no grounded generation call is made. Index-loading and embedding-identity errors are shown rather than bypassed.

## Governance and limitations

- The adapter loads an existing index only; it does not crawl, download, verify, or index documents.
- The registry's eligibility gate remains authoritative. Documents must have verified status, a permitted reuse status, reviewer identity, review date, and permission evidence.
- The NDMA 2026 report with unknown reuse status remains ineligible.
- The current registry has no eligible document, and this deployment has no committed vector index. Evidence-grounded mode therefore remains unavailable until an eligible corpus is lawfully curated and indexed.
- Community profiles remain simulated demonstration data. Retrieved documents do not validate those simulated profiles.
- General AI planning mode is not source-grounded and must not be represented as a cited research answer.
- This integration does not provide live forecasts, official warnings, emergency operations, or validated local risk estimates.
