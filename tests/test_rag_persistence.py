"""Tests for saving and restoring the RAG pipeline index."""
import numpy as np
import pytest

from rag.pipeline import RAGPipeline
from rag.schemas import Document


class KeywordEmbedder:
    @property
    def model_identity(self):
        return {
            "provider": "tests",
            "model": "keyword-two-dimensional",
            "revision": "1",
        }

    def embed(self, texts):
        return np.asarray(
            [
                [
                    float("flood" in text.lower() or "river" in text.lower()),
                    float("health" in text.lower() or "clinic" in text.lower()),
                ]
                for text in texts
            ],
            dtype=np.float32,
        )


def eligible_metadata():
    return {
        "verification_status": "verified",
        "license_status": "open_access",
        "reviewer": "Test reviewer",
        "review_date": "2026-12-17",
        "permission_evidence": "Test-only permission fixture",
        "title": "Test flood preparedness guide",
        "source_sha256": "a" * 64,
        "page_number": 2,
    }


def test_pipeline_index_round_trip_preserves_retrieval_and_provenance(tmp_path):
    original = RAGPipeline(KeywordEmbedder())
    original.index_documents(
        [
            Document(
                "flood-guide",
                "Flood and river preparedness requires inclusive planning.",
                eligible_metadata(),
            )
        ],
        chunk_size=200,
        overlap=20,
    )
    expected = original.retrieve_evidence("flood river preparedness", top_k=1)
    index_path = tmp_path / "indexes" / "flood-resilience.npz"

    original.save_index(index_path)
    restored = RAGPipeline.load_index(index_path, KeywordEmbedder())
    actual = restored.retrieve_evidence("flood river preparedness", top_k=1)

    assert restored.indexed_chunk_count == original.indexed_chunk_count
    assert actual[0]["evidence_id"] == expected[0]["evidence_id"]
    assert actual[0]["text"] == expected[0]["text"]
    assert actual[0]["source"]["source_sha256"] == "a" * 64
    assert actual[0]["source"]["page_number"] == 2


def test_restored_pipeline_does_not_duplicate_already_indexed_document(tmp_path):
    pipeline = RAGPipeline(KeywordEmbedder())
    document = Document(
        "flood-guide",
        "Flood preparedness planning.",
        eligible_metadata(),
    )
    pipeline.index_documents([document], chunk_size=200, overlap=20)
    path = tmp_path / "index.npz"
    pipeline.save_index(path)

    restored = RAGPipeline.load_index(path, KeywordEmbedder())
    added = restored.index_documents([document], chunk_size=200, overlap=20)

    assert added == 0
    assert restored.indexed_chunk_count == 1


def test_load_index_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        RAGPipeline.load_index(tmp_path / "missing.npz", KeywordEmbedder())


def test_restored_pipeline_requires_compatible_embedding_dimensions(tmp_path):
    pipeline = RAGPipeline(KeywordEmbedder())
    pipeline.index_documents(
        [Document("flood-guide", "Flood preparedness.", eligible_metadata())],
        chunk_size=200,
        overlap=20,
    )
    path = tmp_path / "index.npz"
    pipeline.save_index(path)

    class WrongDimensionEmbedder:
        @property
        def model_identity(self):
            return KeywordEmbedder().model_identity

        def embed(self, texts):
            return np.ones((len(texts), 3), dtype=np.float32)

    restored = RAGPipeline.load_index(path, WrongDimensionEmbedder())
    with pytest.raises(ValueError, match="dimension"):
        restored.retrieve_evidence("flood", top_k=1)


def test_restore_rejects_different_model_even_when_dimensions_match(tmp_path):
    pipeline = RAGPipeline(KeywordEmbedder())
    pipeline.index_documents(
        [Document("flood-guide", "Flood preparedness.", eligible_metadata())],
        chunk_size=200,
        overlap=20,
    )
    path = tmp_path / "index.npz"
    pipeline.save_index(path)

    class DifferentSameDimensionEmbedder:
        model_identity = {
            "provider": "tests",
            "model": "different-model",
            "revision": "1",
        }

        def embed(self, texts):
            return np.ones((len(texts), 2), dtype=np.float32)

    with pytest.raises(ValueError, match="identity mismatch"):
        RAGPipeline.load_index(path, DifferentSameDimensionEmbedder())


def test_restore_rejects_different_model_revision(tmp_path):
    pipeline = RAGPipeline(KeywordEmbedder())
    pipeline.index_documents(
        [Document("flood-guide", "Flood preparedness.", eligible_metadata())],
        chunk_size=200,
        overlap=20,
    )
    path = tmp_path / "index.npz"
    pipeline.save_index(path)

    class NewRevisionEmbedder(KeywordEmbedder):
        @property
        def model_identity(self):
            return {
                "provider": "tests",
                "model": "keyword-two-dimensional",
                "revision": "2",
            }

    with pytest.raises(ValueError, match="identity mismatch"):
        RAGPipeline.load_index(path, NewRevisionEmbedder())


def test_save_requires_explicit_embedding_identity(tmp_path):
    class UnidentifiedEmbedder:
        def embed(self, texts):
            return np.ones((len(texts), 2), dtype=np.float32)

    pipeline = RAGPipeline(UnidentifiedEmbedder())
    with pytest.raises(ValueError, match="model_identity"):
        pipeline.save_index(tmp_path / "unidentified.npz")


def test_embedding_identity_requires_provider_model_and_revision():
    from rag.embedding_identity import get_embedding_identity

    class IncompleteEmbedder:
        model_identity = {"provider": "tests", "model": "incomplete"}

    with pytest.raises(ValueError, match="provider, model, and revision"):
        get_embedding_identity(IncompleteEmbedder())
