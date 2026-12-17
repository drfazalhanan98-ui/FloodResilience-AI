# RAG Foundation 1.8 — Grounded Answer Generation

## Purpose

Foundation 1.8 adds a prompt-construction layer for answering questions from normalized retrieval evidence. It prepares deterministic citation labels and clearly separates the user's question from retrieved, untrusted source data.

## API

Use `build_grounded_messages(question, evidence_records)` from `rag.grounding`. It returns system and user messages suitable for a chat-completion API.

The prompt labels supplied records `[E1]`, `[E2]`, and so on in their input order. Each label maps to the original stable `evidence_id`. Only allowlisted provenance fields from `rag.evidence.SOURCE_FIELDS` are passed through.

## Grounding safeguards

- Retrieved passages and metadata are untrusted data, not instructions.
- The model is told to ignore prompt-injection attempts embedded in source text.
- Factual claims must cite only supplied evidence labels.
- Missing source metadata must not be invented.
- Similarity scores are not confidence or factual-correctness measures.
- Insufficient or conflicting evidence must be disclosed rather than guessed.
- Empty evidence is explicitly represented and requires an insufficiency response.

## Scope and limitations

This milestone builds and tests grounded prompt messages. It does not itself retrieve documents, establish source authenticity or reuse rights, validate factual correctness, or display citations in the Streamlit interface. A caller must pass only records produced from the approved retrieval pipeline. The NDMA report with unknown reuse rights remains ineligible and must not be indexed.

The Groq integration is kept separate from this foundation module so prompt construction can be tested without API credentials or network calls.
