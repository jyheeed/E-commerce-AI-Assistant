"""Publish a versioned sparse BM25 snapshot after explicit real-index confirmation."""

import argparse
import json

from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.sparse import FastEmbedSparseEmbedder
from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--confirm-real-indexing",
        action="store_true",
        help="required before writing a sparse snapshot to the configured Qdrant server",
    )
    parser.add_argument(
        "--download-model",
        action="store_true",
        help="allow downloading FastEmbed BM25 analyzer files when absent from cache",
    )
    args = parser.parse_args()
    if not args.confirm_real_indexing:
        parser.error(
            "Real indexing is gated; review R09 and explicitly pass --confirm-real-indexing"
        )
    settings = Settings()
    embedder = FastEmbedSparseEmbedder(settings, allow_download=args.download_model)
    client = QdrantClient(url=str(settings.qdrant_url), timeout=settings.qdrant_timeout_seconds)
    try:
        report = SparsePolicyIndex(
            client, embedder, f"{settings.qdrant_collection}_sparse"
        ).synchronize(settings.policies_registry)
        print(json.dumps(report, indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()
