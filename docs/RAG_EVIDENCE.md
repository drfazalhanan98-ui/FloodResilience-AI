# RAG Foundation 1.7 — Evidence Records

## Purpose

Foundation 1.7 adds a stable evidence-record representation between vector retrieval and downstream answer generation or presentation.

## Evidence record

Each retrieved passage is normalized into:

- `evidence_id`: stable chunk identifier.
- `document_id` and `chunk_id`: source document and passage identity.
- `text`: retrieved passage text.
- `similarity_score`: vector similarity ranking value.
- `source`: only provenance fields actually present on the chunk.

Source metadata may include title, issuing organization, source URL or filename, SHA-256 checksum, source version, PDF page number, publication year, document type, geographic relevance, language, verification and licence status, reviewer details, and chunk offsets.

## Safeguards

- Missing bibliographic fields are omitted; no title, URL, page, or citation is fabricated.
- Similarity scores are ranking signals, not probabilities, confidence scores, or proof of factual correctness.
- Non-finite scores, empty passage text, malformed result objects, and duplicate chunk identifiers are rejected.
- Existing registry eligibility checks in the retriever remain authoritative and unchanged.
- Evidence records do not themselves establish source authenticity, permission, or factual correctness.
- The NDMA report with unknown reuse rights remains ineligible and must not be indexed.

## API

Use `build_evidence_records(retrieved_chunks)` from `rag.evidence` to create JSON-serializable evidence records for later grounded generation and Streamlit presentation.

This milestone does not yet connect retrieval to the Groq AI Advisor or generate user-facing citations.
