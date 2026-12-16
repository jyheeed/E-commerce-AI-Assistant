"""Optional rewrite and reranking orchestration over existing read-only retrieval."""

from pathlib import Path
from time import perf_counter

from ecommerce_assistant.embeddings.dense import DenseEmbedder
from ecommerce_assistant.retrieval.dense import (
    PolicySearchRequest,
    PolicySearchResponse,
    RetrievalMethod,
)
from ecommerce_assistant.retrieval.hybrid import HybridSearchConfig, PolicyRetrievalService
from ecommerce_assistant.retrieval.reranking import CrossEncoderReranker
from ecommerce_assistant.retrieval.rewriting import QueryRewriter
from ecommerce_assistant.retrieval.traces import RerankingTrace


class AdvancedPolicyRetrievalService:
    """Coordinate execution options without changing index schemas or generation."""

    def __init__(self, base: PolicyRetrievalService, reranker: CrossEncoderReranker,
                 rewriter: QueryRewriter) -> None:
        self.base = base
        self.reranker = reranker
        self.rewriter = rewriter

    @property
    def embedder(self) -> DenseEmbedder:
        """Keep the canonical dense assembly contract."""
        return self.base.embedder

    @property
    def config(self) -> HybridSearchConfig:
        """Expose the existing RRF configuration for evaluation provenance."""
        return self.base.config

    def search(self, registry_path: Path, request: PolicySearchRequest, *,
               method: RetrievalMethod = "hybrid", rewrite: bool = False
               ) -> PolicySearchResponse:
        """Use rewritten text for retrieval and original text for reranking/generation."""
        rerank = method == "hybrid_reranked"
        if method not in {"dense", "sparse", "hybrid", "hybrid_reranked"}:
            raise ValueError("Unsupported retrieval method")
        if rerank and request.k > self.reranker.config.candidates:
            raise ValueError("Final k exceeds the reranking candidate budget")
        trace = self.rewriter.rewrite(request.query, enabled=rewrite)
        candidate_request = PolicySearchRequest.model_validate({
            **request.model_dump(),
            "query": trace.rewritten_query,
            "k": self.reranker.config.candidates if rerank else request.k,
        })
        # Per-branch depths must expose enough candidates for the requested union.
        # Reuse the same index objects without mutating the shared service.
        base = self.base
        if rerank:
            base = PolicyRetrievalService(
                base.dense_index, base.sparse_index,
                base.config.model_copy(update={
                    "dense_candidates": self.reranker.config.candidates,
                    "sparse_candidates": self.reranker.config.candidates,
                }),
            )
        retrieval_started = perf_counter()
        response = base.search(
            registry_path, candidate_request, method="hybrid" if rerank else method
        )
        response = response.model_copy(update={
            "query": request.query, "rewrite": trace,
            "retrieval_ms": (perf_counter() - retrieval_started) * 1000,
        })
        if rerank:
            started = perf_counter()
            count = len(response.hits)
            response = self.reranker.rerank(
                response, question=request.query, top_k=request.k
            )
            response = response.model_copy(update={
                "method": "hybrid_reranked",
                "reranking": RerankingTrace(
                    spec=self.reranker.spec, candidate_count=count,
                    latency_ms=(perf_counter() - started) * 1000,
                ),
            })
        self.base._verify_corpus_unchanged(registry_path, response.corpus_snapshot)
        return PolicySearchResponse.model_validate(response.model_dump())
