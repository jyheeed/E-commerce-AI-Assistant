"""Factories shared by MCP, command-line validation and the application."""

from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder
from ecommerce_assistant.embeddings.sparse import FastEmbedSparseEmbedder
from ecommerce_assistant.retrieval.advanced import AdvancedPolicyRetrievalService
from ecommerce_assistant.retrieval.dense import DensePolicyIndex
from ecommerce_assistant.retrieval.hybrid import PolicyRetrievalService
from ecommerce_assistant.retrieval.reranking import CrossEncoderReranker
from ecommerce_assistant.retrieval.rewriting import QueryRewriter
from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex


def qdrant_client(settings: Settings) -> QdrantClient:
    """Choose an explicitly configured local demonstration or the real server."""
    if settings.qdrant_local_path is not None:
        return QdrantClient(path=str(settings.qdrant_local_path.resolve()))
    return QdrantClient(url=str(settings.qdrant_url), timeout=settings.qdrant_timeout_seconds)


def retrieval_service(settings: Settings, client: QdrantClient) -> AdvancedPolicyRetrievalService:
    """Reuse all existing retrieval services; models remain lazy/local-only."""
    return AdvancedPolicyRetrievalService(
        PolicyRetrievalService(
            DensePolicyIndex(
                client, SentenceTransformerEmbedder(settings), settings.qdrant_collection
            ),
            SparsePolicyIndex(
                client, FastEmbedSparseEmbedder(settings), settings.qdrant_collection + "_sparse"
            ),
        ),
        CrossEncoderReranker(settings),
        QueryRewriter(settings),
    )
