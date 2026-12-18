"""Build the persistent RAG index from eligible local knowledge-base sources.

Run from the repository root:
    python scripts/build_rag_index.py

Optional environment variables:
    RAG_EMBEDDING_BACKEND (default: hashing)
    RAG_EMBEDDING_MODEL (semantic backend only)
    RAG_EMBEDDING_REVISION (semantic backend only)
"""
from __future__ import annotations

import os
from pathlib import Path

from rag.embeddings import HashingEmbedder, SentenceTransformerEmbedder
from rag.ingestion import ingest_registered_document
from rag.pipeline import RAGPipeline
from rag.registry import is_retrieval_eligible, load_registry


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "knowledge_base" / "registry.json"
INDEX_PATH = ROOT / "knowledge_base" / "vector_index.npz"


def build_index() -> int:
    records = load_registry(REGISTRY_PATH)
    documents = []
    rejected = []

    for record in records:
        if not is_retrieval_eligible(record):
            rejected.append(record.get("document_id", "<unknown>"))
            continue
        relative_path = record.get("local_path")
        if not isinstance(relative_path, str) or not relative_path.strip():
            rejected.append(record["document_id"])
            continue
        source_path = (ROOT / relative_path).resolve()
        if ROOT.resolve() not in source_path.parents:
            raise ValueError(
                f"Registry source path escapes the repository: {relative_path}"
            )
        documents.extend(ingest_registered_document(source_path, record))

    if not documents:
        raise RuntimeError(
            "No eligible local source documents were found. "
            "Review the registry and add permitted, verified source files first."
        )

    backend = os.getenv("RAG_EMBEDDING_BACKEND", "hashing").strip().lower()
    if backend == "hashing":
        embedder = HashingEmbedder()
    elif backend == "sentence-transformers":
        model_name = os.getenv(
            "RAG_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
        )
        model_revision = os.getenv("RAG_EMBEDDING_REVISION", "unspecified")
        embedder = SentenceTransformerEmbedder(
            model_name=model_name,
            model_revision=model_revision,
        )
    else:
        raise ValueError(
            "RAG_EMBEDDING_BACKEND must be 'hashing' or 'sentence-transformers'."
        )

    pipeline = RAGPipeline(embedder)
    chunk_count = pipeline.index_documents(documents)
    if chunk_count < 1:
        raise RuntimeError(
            "No new chunks were indexed. Check whether the selected sources "
            "contain extractable text and whether the index is already current."
        )
    pipeline.save_index(INDEX_PATH)

    print(f"Indexed chunks: {pipeline.indexed_chunk_count}")
    print(f"Eligible source documents: {len(documents)} document records")
    print(f"Excluded registry records: {len(rejected)}")
    print(f"Index path: {INDEX_PATH}")
    print(f"Embedding backend: {backend}")
    return pipeline.indexed_chunk_count


if __name__ == "__main__":
    build_index()
