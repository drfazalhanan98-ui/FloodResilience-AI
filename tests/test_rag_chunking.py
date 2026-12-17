"""Tests for deterministic, provenance-aware RAG chunking."""
import pytest

from rag.chunking import CHUNKING_VERSION, chunk_document
from rag.schemas import Document


def test_chunking_preserves_document_and_page_provenance():
    metadata = {
        "title": "Flood Assessment",
        "page_number": 14,
        "source_sha256": "a" * 64,
        "verification_status": "verified",
        "license_status": "open_access",
    }
    document = Document("report-page-14", "Flood risk affects roads. " * 12, metadata)

    chunks = chunk_document(document, chunk_size=80, overlap=15)

    assert len(chunks) > 1
    for index, chunk in enumerate(chunks):
        assert chunk.document_id == "report-page-14"
        assert chunk.chunk_id == f"report-page-14::chunk-{index}"
        assert chunk.metadata["page_number"] == 14
        assert chunk.metadata["source_sha256"] == "a" * 64
        assert chunk.metadata["verification_status"] == "verified"
        assert chunk.metadata["chunk_index"] == index
        assert chunk.metadata["chunking_version"] == CHUNKING_VERSION
        assert chunk.metadata["chunk_size_chars"] == len(chunk.text)
        assert chunk.metadata["chunk_start_char"] < chunk.metadata["chunk_end_char"]


def test_chunk_offsets_reconstruct_each_chunk_from_normalized_text():
    original = "  Flood\\n\\tpreparedness protects   communities.  " * 8
    normalized = " ".join(original.split())
    document = Document("doc-offsets", original, {"source_file": "report.txt"})

    chunks = chunk_document(document, chunk_size=60, overlap=12)

    for chunk in chunks:
        start = chunk.metadata["chunk_start_char"]
        end = chunk.metadata["chunk_end_char"]
        assert normalized[start:end] == chunk.text


def test_chunking_is_deterministic():
    document = Document("stable-doc", "Community resilience requires planning. " * 20, {
        "page_number": 3
    })

    first = chunk_document(document, chunk_size=100, overlap=20)
    second = chunk_document(document, chunk_size=100, overlap=20)

    assert [(c.chunk_id, c.text, c.metadata) for c in first] == [
        (c.chunk_id, c.text, c.metadata) for c in second
    ]


def test_chunking_does_not_mutate_document_metadata():
    metadata = {"page_number": 7, "source_sha256": "b" * 64}
    original = dict(metadata)
    document = Document("doc-immutable", "Flood preparedness. " * 10, metadata)

    chunk_document(document, chunk_size=50, overlap=10)

    assert document.metadata == original


def test_empty_or_whitespace_document_returns_no_chunks():
    assert chunk_document(Document("empty", "   \\n\\t  ")) == []


@pytest.mark.parametrize(
    ("chunk_size", "overlap"),
    [(0, 0), (-1, 0), (10, -1), (10, 10), (10, 11)],
)
def test_invalid_chunk_parameters_are_rejected(chunk_size, overlap):
    document = Document("invalid", "Some source text.")

    with pytest.raises(ValueError):
        chunk_document(document, chunk_size=chunk_size, overlap=overlap)


def test_single_short_document_produces_one_chunk():
    document = Document("short-doc", "Short source passage.", {"page_number": 2})

    chunks = chunk_document(document, chunk_size=100, overlap=10)

    assert len(chunks) == 1
    assert chunks[0].text == "Short source passage."
    assert chunks[0].metadata["chunk_start_char"] == 0
    assert chunks[0].metadata["chunk_end_char"] == len(chunks[0].text)
