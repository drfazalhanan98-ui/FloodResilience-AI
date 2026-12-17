# RAG Foundation 1.13 — Document Deduplication and Version Control

## Purpose

This milestone prevents repeated content from being embedded more than once under the same index and makes document updates explicit. It operates on extracted document text and stable registry document IDs.

## Content identity

- The retriever calculates SHA-256 over whitespace-normalized extracted text.
- The fingerprint is stored in each chunk as `rag_content_sha256` and survives index persistence.
- Re-submitting the same document ID with the same normalized content is idempotent and adds zero chunks.
- Identical normalized content submitted under a different document ID is rejected for curator review. It is not silently attributed to either registry record.
- A changed document submitted under an already indexed ID is rejected by normal indexing and cannot silently leave stale chunks in place.

The content fingerprint identifies extracted text, not the original file bytes. The ingestion layer's `source_sha256` remains the separate checksum for the exact source file.

## Controlled version replacement

Use `RAGRetriever.replace_document(document)` only after the source curator has reviewed the updated source and updated its `source_version` (or `version`) in the registry metadata.

Replacement behavior:

1. The stable document ID must already exist in the index.
2. The replacement must pass the existing verification and reuse-right eligibility gate.
3. The recorded source version must differ from the currently indexed version.
4. The replacement content must not duplicate another indexed document.
5. New chunks and embeddings are prepared and structurally validated before old chunks are removed.
6. The old chunks are removed and the new version's chunks are indexed under the same document ID.

If validation or embedding preparation fails, the previous indexed version remains intact. A source version label is curator-supplied metadata; the system does not independently authenticate publication history.

## Persistence

The content fingerprint and source-version metadata are stored with chunk provenance in the existing identity-governed index archive. After restoring an index, the retriever can still identify identical content and prevent duplicate indexing.

## Governance and limits

- Deduplication is based on normalized extracted text; semantically similar but non-identical documents are not considered duplicates.
- Distinct source records with identical text are rejected for human review rather than automatically merged.
- Replacing a document does not approve its rights or verify its authenticity.
- The RAG 1.3 eligibility gate remains mandatory for both initial indexing and replacement.
- This milestone does not add automatic registry edits, source downloads, OCR, semantic deduplication, multi-user locking, or an audit database of every historical version.
- The vector index retains the currently active version, not a complete archive of every superseded embedding. Preserve source files and registry history separately.

## Tests

Offline tests cover whitespace-normalized duplicate detection, cross-ID duplicate rejection, changed-content rejection, version-increment requirements, rights-gate enforcement during replacement, duplicate replacement protection, and persistence of fingerprints.
