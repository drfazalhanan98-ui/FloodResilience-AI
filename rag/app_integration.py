"""Application adapter for loading a governed, persistent RAG index."""
from pathlib import Path
from typing import Any


def load_advisor_pipeline(
    index_path: str | Path,
    *,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    model_revision: str = "unspecified",
) -> Any:
    """Load an existing index using its explicitly configured embedder identity.

    This function never creates an index or downloads source documents. The
    index must already have been built from registry-eligible documents.
    """
    path = Path(index_path)
    if not path.is_file():
        raise FileNotFoundError(f"RAG vector index does not exist: {path}")

    from rag.embeddings import SentenceTransformerEmbedder
    from rag.pipeline import RAGPipeline

    embedder = SentenceTransformerEmbedder(
        model_name=model_name,
        model_revision=model_revision,
    )
    return RAGPipeline.load_index(path, embedder)
