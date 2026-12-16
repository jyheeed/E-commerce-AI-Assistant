"""Search existing snapshots with optional CrossEncoder and bounded query rewriting."""

import argparse
import json

from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder
from ecommerce_assistant.embeddings.sparse import FastEmbedSparseEmbedder
from ecommerce_assistant.retrieval.advanced import AdvancedPolicyRetrievalService
from ecommerce_assistant.retrieval.dense import DensePolicyIndex, PolicySearchRequest
from ecommerce_assistant.retrieval.hybrid import HybridSearchConfig, PolicyRetrievalService
from ecommerce_assistant.retrieval.reranking import CrossEncoderReranker, RerankingConfig
from ecommerce_assistant.retrieval.rewriting import QueryRewriter
from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument(
        "--method", choices=("dense", "sparse", "hybrid", "hybrid_reranked"),
        default="hybrid_reranked",
    )
    parser.add_argument("--candidates", type=int, default=20)
    parser.add_argument("--rewrite", action="store_true")
    parser.add_argument("--allow-rewrite-api", action="store_true")
    parser.add_argument("--download-model", action="store_true")

    parser.add_argument("--category")
    parser.add_argument("--document-id")
    parser.add_argument("--version")
    parser.add_argument("--k", type=int)
    parser.add_argument("--dense-candidates", type=int, default=10)
    parser.add_argument("--sparse-candidates", type=int, default=10)
    parser.add_argument("--rrf-constant", type=int, default=60)
    args = parser.parse_args()
    settings = Settings()
    request = PolicySearchRequest(
        query=args.query,
        k=args.k if args.k is not None else settings.retrieval_k,
        category=args.category,
        document_id=args.document_id,
        version=args.version,
    )
    config = HybridSearchConfig(
        dense_candidates=args.dense_candidates,
        sparse_candidates=args.sparse_candidates,
        rrf_constant=args.rrf_constant,
    )
    client = QdrantClient(
        url=str(settings.qdrant_url),
        timeout=settings.qdrant_timeout_seconds,
    )
    try:
        service = PolicyRetrievalService(
            DensePolicyIndex(
                client,
                SentenceTransformerEmbedder(settings),
                settings.qdrant_collection,
            ),
            SparsePolicyIndex(
                client,
                FastEmbedSparseEmbedder(settings),
                f"{settings.qdrant_collection}_sparse",
            ),
            config,
        )
        advanced = AdvancedPolicyRetrievalService(
            service,
            CrossEncoderReranker(
                settings, RerankingConfig(
                    candidates=args.candidates, batch_size=settings.reranker_batch_size
                ), allow_download=args.download_model,
            ),
            QueryRewriter(settings, allow_api=args.allow_rewrite_api),
        )
        response = advanced.search(
            settings.policies_registry,
            request,
            method=args.method, rewrite=args.rewrite,
        )
        print(json.dumps(response.model_dump(mode="json"), ensure_ascii=False, indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()
