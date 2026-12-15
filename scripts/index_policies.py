"""Synchronize active policy chunks into a verified dense Qdrant snapshot."""

import argparse
import json

from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder
from ecommerce_assistant.retrieval.dense import DensePolicyIndex


def main() -> None:
    """Allow model download only with an explicit flag; no LLM or Groq is involved."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download-model", action="store_true")
    args = parser.parse_args()
    settings = Settings()
    embedder = SentenceTransformerEmbedder(settings, allow_download=args.download_model)
    client = QdrantClient(url=str(settings.qdrant_url), timeout=settings.qdrant_timeout_seconds)
    try:
        report = DensePolicyIndex(client, embedder, settings.qdrant_collection).synchronize(
            settings.policies_registry
        )
        print(json.dumps(report, indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()
