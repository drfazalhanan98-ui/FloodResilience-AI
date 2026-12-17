# RAG Foundation 1.6 — Provenance-Aware Chunking

## Purpose

Foundation 1.6 hardens the existing deterministic character-based chunker so every chunk can be traced to its document and, where applicable, its PDF page.

## Chunk metadata

Each chunk retains a copy of the source document metadata and adds:

- `chunk_index`: zero-based position within the document/page.
- `chunk_start_char` and `chunk_end_char`: half-open character offsets for the chunk text.
- `chunk_size_chars`: actual chunk text length.
- `configured_chunk_size_chars`: requested maximum chunk size.
- `configured_overlap_chars`: requested overlap setting.
- `chunking_version`: chunking implementation version (`1.1`).

Chunk IDs remain deterministic: `<document_id>::chunk-<index>`.

## Offset interpretation

Offsets refer to the whitespace-normalized text processed by the chunker. They are not byte offsets and do not refer to the exact raw PDF or source-file byte positions. For PDF ingestion, page-level documents carry `page_number`; each page is chunked independently, so a chunk does not silently cross a PDF page boundary.

## Governance and limitations

- Chunking is not source approval. The registry and retriever eligibility gates remain authoritative.
- The chunker preserves source checksum, title, issuer, page number, verification, and reuse metadata supplied by ingestion.
- Chunking does not download, verify, or grant permission for source material.
- Character-based chunk sizes are not token counts.
- The configured overlap is a target setting; word-boundary adjustment can affect the exact overlap between adjacent chunks.
- Chunk IDs are stable for the same document ID and chunking parameters/content, but may change when source text or chunking parameters change.

## Tests

The chunking test suite covers source/page provenance, offset consistency, deterministic output, metadata immutability, empty input, short documents, and invalid parameters.
