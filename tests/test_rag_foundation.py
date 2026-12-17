"""Offline unit tests for RAG Foundation 1.0."""
from pathlib import Path
import numpy as np
import pytest
from rag.chunking import chunk_document
from rag.document_loader import load_pdf_document, load_text_document
from rag.retriever import RAGRetriever
from rag.schemas import Document, TextChunk
from rag.vector_store import NumpyVectorStore

class KeywordEmbedder:
    def embed(self, texts):
        rows = []
        for text in texts:
            value = text.lower()
            rows.append([float("flood" in value or "river" in value), float("health" in value or "clinic" in value), float("livelihood" in value or "income" in value)])
        return np.asarray(rows, dtype=np.float32)

def test_chunking_retains_provenance():
    doc = Document("guidance", "Flood preparedness protects households. Community planning supports action.", {"title": "Preparedness", "verification_status": "verified"})
    chunks = chunk_document(doc, 38, 8)
    assert len(chunks) >= 2
    assert chunks[0].document_id == "guidance"
    assert chunks[0].metadata["title"] == "Preparedness"
    assert chunks[0].metadata["chunk_index"] == 0

def test_chunking_validates_parameters_and_blank_text():
    doc = Document("doc", "Some source text.")
    with pytest.raises(ValueError, match="chunk_size"):
        chunk_document(doc, 0)
    with pytest.raises(ValueError, match="overlap"):
        chunk_document(doc, 10, 10)
    assert chunk_document(Document("blank", "  ")) == []

def test_text_loader_sets_unverified_by_default(tmp_path: Path):
    path = tmp_path / "preparedness.md"
    path.write_text("# Flood preparedness\nProtect vulnerable households.", encoding="utf-8")
    doc = load_text_document(path)
    assert doc.document_id == "preparedness"
    assert doc.metadata["verification_status"] == "unverified"
    assert doc.metadata["source_file"] == "preparedness.md"

def test_text_loader_rejects_bad_file_types_and_empty_files(tmp_path: Path):
    path = tmp_path / "file.docx"
    path.write_text("text", encoding="utf-8")
    with pytest.raises(ValueError, match="Supported text formats"):
        load_text_document(path)
    empty = tmp_path / "empty.txt"
    empty.write_text(" ", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        load_text_document(empty)

def test_pdf_loader_gives_clear_optional_dependency_error(monkeypatch, tmp_path: Path):
    import builtins
    original = builtins.__import__
    def fake_import(name, *args, **kwargs):
        if name == "fitz":
            raise ImportError("missing")
        return original(name, *args, **kwargs)
    monkeypatch.setattr(builtins, "__import__", fake_import)
    with pytest.raises(RuntimeError, match="requirements-rag.txt"):
        load_pdf_document(tmp_path / "document.pdf")

def test_numpy_store_cosine_ranking_and_validation():
    store = NumpyVectorStore()
    chunks = [TextChunk("f", "f", "Flood"), TextChunk("h", "h", "Health")]
    store.add(chunks, np.asarray([[1, 0], [0, 1]], dtype=np.float32))
    found = store.search(np.asarray([0.9, 0.1]), top_k=2)
    assert found[0].chunk.chunk_id == "f"
    assert found[0].score > found[1].score
    with pytest.raises(ValueError, match="top_k"):
        store.search(np.asarray([1, 0]), 0)
    with pytest.raises(ValueError, match="dimension"):
        store.search(np.asarray([1, 0, 0]))

def test_retriever_finds_relevant_passage_and_metadata():
    retriever = RAGRetriever(KeywordEmbedder())
    docs = [
        Document("flood", "Flood and river preparedness requires inclusive planning.", {"title": "Flood Preparedness", "page_number": 2, "verification_status": "verified", "license_status": "open_access", "reviewer": "test_reviewer", "review_date": "2026-12-17", "permission_evidence": "Test fixture permission evidence."}),
        Document("health", "Health clinics need continuity plans during emergencies.", {"title": "Health Continuity", "page_number": 4, "verification_status": "verified", "license_status": "open_access", "reviewer": "test_reviewer", "review_date": "2026-12-17", "permission_evidence": "Test fixture permission evidence."}),
        Document("income", "Protect household income and livelihoods during recovery.", {"title": "Livelihood Recovery", "verification_status": "verified", "license_status": "open_access", "reviewer": "test_reviewer", "review_date": "2026-12-17", "permission_evidence": "Test fixture permission evidence."}),
    ]
    assert retriever.index_documents(docs, chunk_size=500, overlap=30) == 3
    results = retriever.retrieve("flood river preparedness", top_k=2)
    assert results[0].chunk.document_id == "flood"
    assert results[0].chunk.metadata["page_number"] == 2
    assert results[0].chunk.metadata["title"] == "Flood Preparedness"

def test_retriever_empty_query_empty_index_and_duplicate_indexing():
    retriever = RAGRetriever(KeywordEmbedder())
    assert retriever.retrieve("flood") == []
    with pytest.raises(ValueError, match="non-empty"):
        retriever.retrieve(" ")
    doc = Document("once", "Flood preparedness.", {"verification_status": "verified", "license_status": "open_access", "reviewer": "test_reviewer", "review_date": "2026-12-17", "permission_evidence": "Test fixture permission evidence."})
    assert retriever.index_documents([doc]) == 1
    assert retriever.index_documents([doc]) == 0
    assert retriever.indexed_chunk_count == 1
