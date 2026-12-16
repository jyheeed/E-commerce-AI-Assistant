"""Allowlisted metadata filters shared by document retrieval methods."""

from qdrant_client import models


def policy_metadata_filter(
    *,
    category: str | None,
    document_id: str | None,
    version: str | None,
) -> models.Filter | None:
    """Build only the supported category, document and version filters."""
    must = [
        models.FieldCondition(key=f"metadata.{key}", match=models.MatchValue(value=value))
        for key, value in (
            ("category", category),
            ("document_id", document_id),
            ("version", version),
        )
        if value is not None
    ]
    return models.Filter(must=must) if must else None
