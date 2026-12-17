# RAG Foundation 1.4 — Controlled Document Ingestion

## Purpose

Foundation 1.4 adds a controlled ingestion entry point for locally archived TXT, Markdown, and PDF documents. It builds on the existing page-aware PDF loader and the RAG 1.3 source-eligibility rules.

## Ingestion sequence

1. A curator supplies a local source file and its existing registry record.
2. The ingestion function checks the record using `is_retrieval_eligible`.
3. Ineligible records are rejected before the file is extracted.
4. The source file is checked for existence and a supported extension.
5. A SHA-256 checksum and file size are calculated.
6. Registry metadata and ingestion provenance are attached to extracted document records.
7. PDF extraction retains page-level document records and page numbers.
8. The resulting documents can be passed to the existing retriever, which independently enforces the same eligibility gate before chunking and indexing.

## Provenance fields

The ingestion layer adds:

- `source_file`: original local filename.
- `source_path`: local path used for this ingestion.
- `source_sha256`: SHA-256 checksum of the original file bytes.
- `source_size_bytes`: file size at ingestion.
- `source_version`: registry version when supplied; otherwise `unversioned`.
- `ingested_at`: UTC timestamp for the extraction event.
- `ingestion_status`: `extracted` after successful extraction.

Existing registry fields, including title, issuing organization, source URL, license status, verification status, reviewer, review date, and permission evidence, are preserved in document metadata.

## Supported formats and limits

- TXT, Markdown, and PDF are supported.
- PDF text extraction uses the optional PyMuPDF dependency in `requirements-rag.txt`.
- Scanned-PDF OCR is not included.
- This milestone does not download documents from URLs, establish copyright permissions, verify source authenticity, or automatically update the source registry.
- A checksum identifies the exact file bytes; it does not prove authenticity or publication status.
- A source version is only as reliable as the version recorded by the curator.

## Governance

Ingestion is not approval. The source must already satisfy the RAG 1.3 gate: `verified` status, a permitted license status, a named reviewer, a review date, and permission evidence. Unknown or restricted reuse status remains ineligible. The downstream retriever retains its independent eligibility check.

## Tests

The ingestion tests cover provenance retention, checksum generation, checksum changes after file modification, rejection of ineligible records, missing audit evidence, unsupported formats, and missing files.
