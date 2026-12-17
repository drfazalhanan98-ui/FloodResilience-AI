# RAG Source Collection Pipeline

## Pipeline

1. **Discover** — identify candidate source portals and individual documents.
2. **Screen** — assess authority, relevance, date, completeness, and reuse terms.
3. **Acquire** — obtain the document from its issuing source and record acquisition details.
4. **Register** — create a document-level entry in `knowledge_base/registry.json`, initially marked `unverified`.
5. **Review** — human reviewer verifies identity, content, geographic applicability, metadata, and permitted use.
6. **Approve** — mark as `verified` only after all required checks pass; otherwise retain as unverified or restricted.
7. **Ingest** — extract text while preserving document identity and page/section metadata.
8. **Index** — embed and persist only retrieval-eligible documents.
9. **Evaluate** — test retrieval relevance, citation fidelity, and abstention when evidence is absent.
10. **Monitor** — review source currency, superseded documents, and index versions.

## Data separation

- `source_catalog.json`: candidate source portals; never used directly as retrieval content.
- `registry.json`: individual document records and eligibility metadata.
- `documents/`: acquired source files only when reuse terms permit repository storage.
- Persistent vector index: derived retrieval artifacts built only from eligible documents.

## Safety boundary

This pipeline creates an evidence base for informational support. It is not an emergency alert service and must not independently issue evacuation orders, predict exact flood timing, or replace NDMA, PDMA, PMD, local administration, or emergency services.
