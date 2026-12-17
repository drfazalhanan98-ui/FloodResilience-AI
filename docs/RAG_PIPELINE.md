# RAG Foundation 1.9 — Retrieval Pipeline

## Purpose

This milestone connects the existing retrieval and grounding components through
`rag.pipeline.RAGPipeline`. It provides one controlled path from eligible,
already-ingested documents to evidence-grounded chat messages.

## Workflow

1. The caller supplies `Document` objects produced by the controlled ingestion
   workflow.
2. `RAGPipeline.index_documents()` delegates to `RAGRetriever`, which applies
   the existing registry eligibility gate before chunking or embedding.
3. Eligible document text is chunked with provenance metadata and embedded.
4. `retrieve_evidence()` embeds a question, performs in-memory vector search,
   and normalizes retrieved chunks with `build_evidence_records()`.
5. `build_messages()` passes those evidence records to
   `build_grounded_messages()`, which produces system and user messages with
   deterministic citation labels and an explicitly delimited untrusted-evidence
   payload.

## Minimal usage

```python
from rag.pipeline import RAGPipeline
from rag.embeddings import SentenceTransformerEmbedder

pipeline = RAGPipeline(SentenceTransformerEmbedder())
pipeline.index_documents(eligible_documents)
messages = pipeline.build_messages(
    "Which communities need flood evacuation support?",
    top_k=5,
)
# Pass messages to an approved LLM caller in a later integration milestone.
```

## Controls and boundaries

- Registry eligibility remains fail-closed: verification, permitted reuse
  status, reviewer, review date, and permission evidence are required.
- Similarity scores remain ranking signals, not factual confidence.
- Empty indexes produce an explicit no-retrieved-evidence prompt.
- The test suite uses a deterministic local fake embedder; it makes no API
  calls and downloads no embedding model.
- The vector store is in-memory for this pipeline instance. Persistence and
  index lifecycle management remain separate concerns.
- This milestone does not call Groq, change the Streamlit interface, download
  source URLs, establish source authenticity, grant reuse rights, or prove the
  factual correctness of retrieved passages.
- The NDMA report whose reuse status is unknown remains ineligible and must
  not be indexed.
