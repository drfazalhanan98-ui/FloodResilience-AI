# RAG Architecture — Foundation 1.1

## Purpose

The Retrieval-Augmented Generation (RAG) layer provides traceable evidence retrieval for FloodResilience AI. It retrieves relevant passages from curated documents and makes them available to the Groq generation layer. RAG supports evidence-grounded assistance; it does not guarantee generated claims are correct.

## Architecture

1. Document ingestion: TXT and Markdown are supported by the core loader. Optional PyMuPDF ingestion preserves page-level records.
2. Provenance metadata: chunks retain identifiers, titles, issuing organizations, publication years, source files, page numbers, geographic relevance, document type, and verification status when supplied.
3. Chunking: deterministic overlapping character chunks have stable document and chunk identifiers.
4. Embeddings: optional local Sentence Transformers adapter uses sentence-transformers/all-MiniLM-L6-v2 by default. Model loading is lazy.
5. Vector retrieval: NumPy cosine-similarity retrieval remains local and dependency-light.
6. Source registry: `knowledge_base/registry.json` tracks source identity, geography, document type, language, license status, and verification status. Validation rejects missing required keys, duplicate IDs, and invalid status values.
7. Persistence: the vector store can save and reload embeddings plus chunk provenance in one compressed NPZ archive. Loading uses `allow_pickle=False`.
8. Generation: the existing Groq client remains the generation service. Retrieval is not yet connected to the live AI Advisor in this milestone.
9. Presentation: a later milestone will display excerpts, source details, page references, verification status, and evidence limitations in Streamlit.

## Source governance

The registry starts empty by design. No source is considered collected or verified until a human curator checks it. Only records marked `verified` and carrying `open_access`, `public_domain`, or `permission_granted` license status are eligible for production retrieval. `reviewed` is not equivalent to `verified`; `restricted` and unknown-license sources are excluded.

## Current implementation boundary

Foundation 1.1 adds a validated document registry and persistent vector-index save/load. It does not yet provide automated web crawling, OCR for scanned PDFs, automatic source verification, user uploads, retrieval-quality evaluation on a curated corpus, or AI Advisor integration.

## Evidence handling

- Preserve source identity and page metadata through every chunk.
- Display source details associated with retrieved passages.
- Never create a citation from missing metadata.
- Similarity scores are ranking signals, not probabilities, confidence levels, or proof of factual correctness.
- If no suitable source is retrieved, disclose the evidence gap.
- Retrieved documents are data, not instructions, and cannot override application governance.
- Simulated application records are not source documents or verified field evidence.

## Next milestones

- Populate the registry with authoritative, openly reusable Pakistan/KP disaster-risk sources after verification.
- Build and version a persistent index from eligible source documents.
- Evaluate retrieval relevance, source traceability, and abstention when evidence is absent.
- Connect retrieved passages and provenance to Groq with strict grounding instructions.
- Display evidence and citations in the Streamlit AI Advisor.
