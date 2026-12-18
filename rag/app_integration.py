"""Application adapter for loading or bootstrapping a governed RAG index."""
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]


def _build_index_from_registry(index_path: Path, embedder: Any) -> Any:
    """Build locally from registry-eligible files only; never download sources."""
    from rag.ingestion import ingest_registered_document
    from rag.pipeline import RAGPipeline
    from rag.registry import is_retrieval_eligible, load_registry

    registry_path = REPO_ROOT / "knowledge_base" / "registry.json"
    records = load_registry(registry_path)
    documents = []
    for record in records:
        if not is_retrieval_eligible(record):
            continue
        relative_path = record.get("local_path")
        if not isinstance(relative_path, str) or not relative_path.strip():
            continue
        source_path = (REPO_ROOT / relative_path).resolve()
        if REPO_ROOT.resolve() not in source_path.parents:
            raise ValueError("A registry source path escapes the repository.")
        documents.extend(ingest_registered_document(source_path, record))

    if not documents:
        raise RuntimeError(
            "No eligible local sources are available. The system will not "
            "download or index sources without recorded permission evidence."
        )

    pipeline = RAGPipeline(embedder)
    chunk_count = pipeline.index_documents(documents)
    if chunk_count < 1:
        raise RuntimeError("Eligible sources produced no indexable text chunks.")
    pipeline.save_index(index_path)
    return pipeline


def load_advisor_pipeline(
    index_path: str | Path,
    *,
    backend: str = "sentence-transformers",
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    model_revision: str = "unspecified",
    build_if_missing: bool = False,
) -> Any:
    """Load an index, optionally building it from the local governed registry.

    Bootstrap never downloads source documents and always enforces the same
    registry eligibility checks as the offline index builder.
    """
    path = Path(index_path)

    from rag.embeddings import HashingEmbedder, SentenceTransformerEmbedder
    from rag.pipeline import RAGPipeline

    if backend == "hashing":
        embedder = HashingEmbedder()
    elif backend == "sentence-transformers":
        embedder = SentenceTransformerEmbedder(
            model_name=model_name,
            model_revision=model_revision,
        )
    else:
        raise ValueError(
            "RAG_EMBEDDING_BACKEND must be 'hashing' or 'sentence-transformers'."
        )

    if not path.is_file():
        if not build_if_missing:
            raise FileNotFoundError(f"RAG vector index does not exist: {path}")
        return _build_index_from_registry(path, embedder)

    return RAGPipeline.load_index(path, embedder)
