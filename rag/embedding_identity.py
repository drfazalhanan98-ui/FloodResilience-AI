"""Stable embedding-model identity validation for persisted RAG indexes."""
from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any


def get_embedding_identity(embedder: Any) -> dict[str, str]:
    """Return a normalized, explicit identity supplied by an embedder."""
    identity = getattr(embedder, "model_identity", None)
    if callable(identity):
        identity = identity()
    if not isinstance(identity, Mapping) or not identity:
        raise ValueError(
            "Embedder must provide a non-empty model_identity mapping "
            "before an index can be saved or restored."
        )
    normalized: dict[str, str] = {}
    for key, value in identity.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Embedding identity keys must be non-empty strings.")
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Embedding identity values must be non-empty strings.")
        normalized[key.strip()] = value.strip()
    if "provider" not in normalized or "model" not in normalized or "revision" not in normalized:
        raise ValueError(
            "Embedding identity must include provider, model, and revision."
        )
    # Ensure the identity is JSON-safe and deterministic.
    return json.loads(json.dumps(normalized, ensure_ascii=False, sort_keys=True))
