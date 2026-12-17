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
