import numpy as np

from rag.embeddings import HashingEmbedder


def test_hashing_embedder_is_deterministic_and_normalized():
    embedder = HashingEmbedder(dimensions=256)
    first = embedder.embed(["Pakistan flood preparedness and river risk"])
    second = embedder.embed(["Pakistan flood preparedness and river risk"])

    assert first.shape == (1, 256)
    assert np.allclose(first, second)
    assert np.isclose(np.linalg.norm(first[0]), 1.0)


def test_hashing_embedder_prefers_shared_terms_over_unrelated_text():
    embedder = HashingEmbedder(dimensions=1024)
    query = embedder.embed(["flood preparedness river monitoring"])[0]
    related = embedder.embed(["river monitoring and flood preparedness"])[0]
    unrelated = embedder.embed(["university sociology classroom teaching"])[0]

    related_score = float(np.dot(query, related))
    unrelated_score = float(np.dot(query, unrelated))
    assert related_score > unrelated_score


def test_hashing_embedder_handles_empty_texts():
    embedder = HashingEmbedder(dimensions=128)
    vectors = embedder.embed(["", "   "])

    assert vectors.shape == (2, 128)
    assert np.isfinite(vectors).all()
