# RAG Architecture — Foundation 1.0

## Purpose
The Retrieval-Augmented Generation (RAG) layer provides traceable evidence retrieval for FloodResilience AI. It retrieves relevant passages from curated documents and makes them available to the Groq generation layer. RAG supports evidence-grounded assistance; it does not guarantee generated claims are correct.

## Architecture
1. Document ingestion: TXT and Markdown are supported by the core loader. Optional PyMuPDF ingestion preserves page-level records.
2. Provenance metadata: chunks retain identifiers, titles, issuing organizations, publication years, source files, page numbers, geographic relevance, document type, and verification status when supplied.
3. Chunking: deterministic overlapping character chunks have stable document and chunk identifiers.
4. Embeddings: optional local Sentence Transformers adapter uses sentence-transformers/all-MiniLM-L6-v2 by default. Model loading is lazy.
5. Vector retrieval: Foundation 1.0 uses an in-memory NumPy cosine-similarity store; no external vector database is required.
6. Generation: the existing Groq client remains the generation service. Retrieval is not yet connected to the live AI Advisor in this milestone.
7. Presentation: a later milestone will display excerpts, source details, page references, and evidence limitations in Streamlit.

## Current implementation boundary
Foundation 1.0 implements local document loading, chunking, embedding adapters, in-memory vector storage, and retrieval. It does not yet provide persistent indexes, automated web crawling, OCR for scanned PDFs, source verification, user uploads, or AI Advisor integration.

## Evidence handling
- Ingested local documents default to unverified unless verification status is explicitly supplied.
- Metadata is retained with every chunk so passages can be traced to a source and page where available.
- Retrieved content is untrusted data, not instructions, and cannot override safety rules.
- If retrieval returns no relevant evidence, disclose the evidence gap rather than fabricate citations.
- Similarity scores are ranking signals, not probabilities, confidence levels, or proof of factual correctness.
- Simulated application records are not source documents or verified field evidence.

## Next milestones
- Foundation 1.1: curated document registry, metadata validation, and persistent index build/load.
- RAG Advisor integration: pass retrieved passages and provenance to Groq with strict grounding instructions.
- Evidence interface: display source title, issuing body, year, page, verification status, and excerpt.
- Evaluation: measure retrieval relevance, source traceability, unsupported claims, and abstention when evidence is absent.
