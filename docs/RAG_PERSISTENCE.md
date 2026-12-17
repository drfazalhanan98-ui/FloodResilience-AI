# RAG Foundation 1.12: Embedding Model Governance

## Purpose

This milestone records the embedding provider, model identifier, and revision in every persisted vector index. Restoration is allowed only when the supplied embedder declares an exact matching identity. Vector dimensionality alone is not sufficient: two different models can emit vectors with the same number of dimensions but incompatible semantic spaces.

## Embedder identity contract

An embedder used for persistence must expose a non-empty `model_identity` mapping with three non-empty string fields:

- `provider`: embedding implementation or provider.
- `model`: exact model identifier.
- `revision`: pinned model revision/version; use an explicit value such as a commit hash or release identifier where available.

Example:

```python
class MyEmbedder:
    model_identity = {
        "provider": "my-provider",
        "model": "my-embedding-model",
        "revision": "v1",
    }

    def embed(self, texts):
        ...
```

The built-in `SentenceTransformerEmbedder` exposes this mapping. Its default revision is `unspecified`; production deployments should provide a pinned revision to make the identity reproducible.

## Persistence and restore behavior

- The NPZ archive stores the identity alongside vectors and chunk provenance.
- `save_index` refuses to persist an index when the embedder has no valid identity.
- `load_index` compares provider, model, and revision before restoring vectors.
- Any identity mismatch fails closed before retrieval.
- Existing vector-dimension checks remain as a second structural safeguard.
- Identity metadata is deterministic JSON and is loaded with pickle deserialization disabled.

## Legacy indexes

Indexes created before this milestone do not contain embedding identity metadata. They are intentionally rejected by the new loader. Rebuild those indexes from their approved source documents using the intended embedder, then save them again. Do not add an override that silently treats an unknown legacy index as compatible.

## Governance and boundaries

- Changing provider, model, or revision requires rebuilding and re-embedding the index.
- A matching declared identity is an operational compatibility check, not cryptographic proof that the underlying model artifact has not changed. Pin immutable model revisions and control model downloads in production.
- Do not mix embeddings from different model identities in one index.
- Registry verification and reuse-right eligibility checks remain mandatory and unchanged.
- The NDMA infrastructure assessment record with unknown reuse status remains ineligible and must not be indexed.
- This milestone does not add model downloads, cloud storage, encryption-at-rest, index signing, automatic rebuilding, Streamlit UI changes, or live data integration.

## Validation

The deterministic local tests cover save/restore, provenance preservation, duplicate-index prevention, missing files, dimensional mismatch, same-dimension model mismatch, revision mismatch, missing identity, and incomplete identity declarations. No external model download or API call is required.
