# RAG Foundation 1.11: Persistent Index Lifecycle

## Purpose

This milestone exposes the vector store's existing local persistence through the RAG retriever and pipeline. A prepared index can be saved to a local NPZ archive and restored in a later process without re-extracting and re-embedding every document.

## Usage

```python
from rag.embeddings import SentenceTransformerEmbedder
from rag.pipeline import RAGPipeline

embedder = SentenceTransformerEmbedder(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Build and populate an index using controlled, eligible documents.
pipeline = RAGPipeline(embedder)
pipeline.index_documents(eligible_documents)

# Persist the index.
pipeline.save_index("data/indexes/flood-resilience.npz")

# In a later process, restore it with the same embedding model/version.
pipeline = RAGPipeline.load_index(
    "data/indexes/flood-resilience.npz",
    embedder,
)
```

## What is preserved

- Embedding vectors.
- Chunk IDs, document IDs, and extracted text.
- Chunk-level provenance metadata, including source checksum and page number where supplied.
- Indexed document IDs are reconstructed after loading, preventing accidental duplicate indexing in the restored process.

The archive is written to a temporary sibling file and then replaced atomically. Loading uses NumPy with pickle deserialization disabled and validates the archive structure, vector/chunk alignment, and chunk record field types.

## Compatibility requirement

The caller must restore the index with the same embedding model and model version used to create it. The archive currently does not record or automatically verify the embedding model identity. A dimension mismatch is detected when retrieval is attempted, but matching dimensions alone do not prove model compatibility.

Do not mix embeddings from different models or versions in one index.

## Governance and boundaries

- Persistence does not make a document eligible. The existing registry eligibility gate remains mandatory at indexing time.
- A saved index should be treated as sensitive research data if its source documents or metadata are restricted.
- Store index archives only in approved local or institutional storage; do not commit private or restricted source content to a public repository.
- This milestone does not add cloud storage, encryption-at-rest, index signing, source re-verification, automatic index rebuilding, or embedding-model fingerprint enforcement.
- The NDMA infrastructure assessment record with unknown reuse status remains ineligible and must not be indexed.
- No Streamlit UI or live data integration is added in this milestone.

## Validation

Tests cover index save/restore, retrieval and provenance preservation, duplicate-index prevention after restore, missing archive handling, and embedding-dimension mismatch. Tests use a deterministic local embedder and require no model downloads or API calls.
