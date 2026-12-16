"""Logical source-corpus fingerprints shared by retrieval branches."""

import hashlib
import json

from ecommerce_assistant.ingestion.chunking import PolicyChunk


def corpus_fingerprint(chunks: tuple[PolicyChunk, ...]) -> str:
    """Hash exact active passage content and provenance independently of model versions."""
    identifiers = [chunk.metadata.chunk_id for chunk in chunks]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Active corpus contains duplicate passage IDs")
    payload = {
        "owner": "ecommerce-assistant/policy-corpus-v1",
        "chunks": [
            chunk.model_dump(mode="json")
            for chunk in sorted(chunks, key=lambda item: item.metadata.chunk_id)
        ],
    }
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=True).encode("utf-8")
    ).hexdigest()
