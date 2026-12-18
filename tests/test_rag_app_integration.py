import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from rag.app_integration import load_advisor_pipeline


def test_missing_index_fails_closed_before_loading_embedding_model(tmp_path):
    missing = tmp_path / "missing-index.npz"

    with pytest.raises(FileNotFoundError, match="does not exist"):
        load_advisor_pipeline(missing)


def test_existing_index_uses_configured_embedding_identity(monkeypatch, tmp_path):
    index_path = tmp_path / "index.npz"
    index_path.write_bytes(b"test-index-placeholder")
    calls = {}

    class FakeEmbedder:
        def __init__(self, model_name, *, model_revision):
            calls["embedder"] = (model_name, model_revision)

    class FakePipeline:
        @classmethod
        def load_index(cls, path, embedder):
            calls["load"] = (Path(path), embedder)
            return SimpleNamespace(indexed_chunk_count=7)

    import rag.embeddings
    import rag.pipeline

    monkeypatch.setattr(rag.embeddings, "SentenceTransformerEmbedder", FakeEmbedder)
    monkeypatch.setattr(rag.pipeline, "RAGPipeline", FakePipeline)

    result = load_advisor_pipeline(
        index_path,
        model_name="example/embedding-model",
        model_revision="commit-123",
    )

    assert calls["embedder"] == ("example/embedding-model", "commit-123")
    assert calls["load"][0] == index_path
    assert calls["load"][1].__class__ is FakeEmbedder
    assert result.indexed_chunk_count == 7


def test_missing_index_bootstraps_only_registry_eligible_local_sources(monkeypatch, tmp_path):
    source_dir = tmp_path / "knowledge_base" / "sources"
    source_dir.mkdir(parents=True)
    source = source_dir / "approved.md"
    source.write_text(
        "# Flood preparedness\n\nGovernance, funding and flood-control "
        "infrastructure are discussed in this Pakistan study.",
        encoding="utf-8",
    )
    registry = {
        "schema_version": "1.0",
        "documents": [
            {
                "document_id": "approved-source",
                "title": "Approved flood preparedness digest",
                "issuing_organization": "Test publisher",
                "publication_year": 2024,
                "source_url": "https://example.org/source",
                "document_type": "Research digest",
                "geographic_relevance": "Pakistan",
                "language": "English",
                "license_status": "open_access",
                "verification_status": "verified",
                "reviewer": "Test reviewer",
                "review_date": "2026-12-18",
                "permission_evidence": "Test permission evidence",
                "local_path": "knowledge_base/sources/approved.md",
            },
            {
                "document_id": "excluded-source",
                "title": "Excluded report",
                "issuing_organization": "Test publisher",
                "publication_year": 2026,
                "source_url": "https://example.org/excluded",
                "document_type": "Report",
                "geographic_relevance": "Pakistan",
                "language": "English",
                "license_status": "unknown",
                "verification_status": "reviewed",
            },
        ],
    }
    registry_path = tmp_path / "knowledge_base" / "registry.json"
    registry_path.write_text(json.dumps(registry), encoding="utf-8")
    monkeypatch.setattr("rag.app_integration.REPO_ROOT", tmp_path)

    index_path = tmp_path / "knowledge_base" / "vector_index.npz"
    pipeline = load_advisor_pipeline(
        index_path, backend="hashing", build_if_missing=True
    )

    assert index_path.is_file()
    assert pipeline.indexed_chunk_count > 0
    evidence = pipeline.retrieve_evidence("Pakistan flood preparedness", top_k=3)
    assert evidence
    assert all(item["document_id"] == "approved-source" for item in evidence)
