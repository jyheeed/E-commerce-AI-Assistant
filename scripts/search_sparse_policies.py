"""Search a previously published sparse BM25 snapshot without downloading models."""

import argparse
import json

from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.sparse import FastEmbedSparseEmbedder
from ecommerce_assistant.retrieval.dense import PolicySearchRequest
from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--category")
    parser.add_argument("--document-id")
    parser.add_argument("--version")
    parser.add_argument("--k", type=int)
    args = parser.parse_args()
    settings = Settings()
    request = PolicySearchRequest(
        query=args.query,
        k=args.k if args.k is not None else settings.retrieval_k,
        category=args.category,
        document_id=args.document_id,
        version=args.version,
    )
    embedder = FastEmbedSparseEmbedder(settings)
    client = QdrantClient(url=str(settings.qdrant_url), timeout=settings.qdrant_timeout_seconds)
    try:
        result = SparsePolicyIndex(
            client, embedder, f"{settings.qdrant_collection}_sparse"
        ).search(settings.policies_registry, request)
        print(json.dumps(result.model_dump(mode="json"), ensure_ascii=True, indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()
