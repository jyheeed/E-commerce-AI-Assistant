"""Coordinated dense, sparse and reciprocal-rank-fusion policy retrieval."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from ecommerce_assistant.embeddings.dense import DenseEmbedder
from ecommerce_assistant.ingestion.chunking import PolicyChunk
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.retrieval.dense import (
    DensePolicyIndex,
    PolicyHit,
    PolicySearchFilters,
    PolicySearchRequest,
    PolicySearchResponse,
    citation_for,
    snapshot_fingerprint,
)
from ecommerce_assistant.retrieval.snapshot import corpus_fingerprint
from ecommerce_assistant.retrieval.sparse import (
    SparsePolicyHit,
    SparsePolicyIndex,
    sparse_snapshot_fingerprint,
)

RetrievalMode = Literal["dense", "sparse", "hybrid"]


class HybridSearchConfig(BaseModel):
    """Validated branch depth and RRF constant for the hybrid method."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    dense_candidates: StrictInt = Field(default=10, ge=1, le=100)
    sparse_candidates: StrictInt = Field(default=10, ge=1, le=100)
    rrf_constant: StrictInt = Field(default=60, ge=1)


class HybridRetrievalError(ValueError):
    """Structured failure for incompatible branch snapshots or evidence."""

    def __init__(
        self,
        code: Literal[
            "corpus_mismatch",
            "snapshot_mismatch",
            "filter_mismatch",
            "passage_mismatch",
            "branch_result_invalid",
            "branch_failure",
        ],
        message: str,
        *,
        branch: Literal["dense", "sparse", "hybrid"],
    ) -> None:
        self.code = code
        self.branch = branch
        super().__init__(message)


def reciprocal_rank_fusion(
    dense_hits: tuple[PolicyHit, ...] | list[PolicyHit],
    sparse_hits: tuple[PolicyHit, ...] | list[PolicyHit],
    *,
    rrf_constant: int = 60,
    top_k: int = 10,
) -> tuple[PolicyHit, ...]:
    """Fuse ranked passages by UUID, preserving scores and ranks from both branches."""
    if type(rrf_constant) is not int or rrf_constant < 1:
        raise ValueError("rrf_constant must be a positive integer")
    if type(top_k) is not int or not 1 <= top_k <= 100:
        raise ValueError("top_k must be an integer from 1 to 100")

    dense_by_id: dict[str, tuple[PolicyHit, int, float]] = {}
    sparse_by_id: dict[str, tuple[PolicyHit, int, float]] = {}

    def collect(
        hits: tuple[PolicyHit, ...] | list[PolicyHit],
        target: dict[str, tuple[PolicyHit, int, float]],
        *,
        branch: Literal["dense", "sparse"],
    ) -> None:
        for position, hit in enumerate(hits, start=1):
            passage_id = hit.chunk.metadata.chunk_id
            branch_rank = hit.dense_rank if branch == "dense" else hit.sparse_rank
            rank = branch_rank if branch_rank is not None else hit.rank
            rank = position if rank is None else rank
            if type(rank) is not int or rank < 1:
                raise ValueError("RRF ranks must start at 1")
            existing = target.get(passage_id)
            if existing is not None and existing[0].chunk != hit.chunk:
                raise HybridRetrievalError(
                    "passage_mismatch",
                    "One retrieval branch returned conflicting content for a passage ID",
                    branch="hybrid",
                )
            score = (
                hit.dense_score if branch == "dense" else hit.sparse_score
            )
            target.setdefault(passage_id, (hit, rank, hit.score if score is None else score))

    collect(dense_hits, dense_by_id, branch="dense")
    collect(sparse_hits, sparse_by_id, branch="sparse")

    combined: list[tuple[float, int, str, PolicyHit, int | None, int | None,
                         float | None, float | None]] = []
    for passage_id in dense_by_id.keys() | sparse_by_id.keys():
        dense = dense_by_id.get(passage_id)
        sparse = sparse_by_id.get(passage_id)
        if dense is not None and sparse is not None and dense[0].chunk != sparse[0].chunk:
            raise HybridRetrievalError(
                "passage_mismatch",
                "Dense and sparse results disagree about canonical passage content",
                branch="hybrid",
            )
        canonical = dense[0] if dense is not None else sparse[0]
        dense_rank = dense[1] if dense is not None else None
        sparse_rank = sparse[1] if sparse is not None else None
        dense_score = dense[2] if dense is not None else None
        sparse_score = sparse[2] if sparse is not None else None
        rrf_score = sum(
            1.0 / (rrf_constant + rank)
            for rank in (dense_rank, sparse_rank)
            if rank is not None
        )
        best_branch_rank = min(
            rank for rank in (dense_rank, sparse_rank) if rank is not None
        )
        combined.append(
            (
                rrf_score,
                best_branch_rank,
                passage_id,
                canonical,
                dense_rank,
                sparse_rank,
                dense_score,
                sparse_score,
            )
        )

    combined.sort(key=lambda item: (-item[0], item[1], item[2]))
    return tuple(
        PolicyHit(
            score=rrf_score,
            chunk=hit.chunk,
            citation=citation_for(hit.chunk),
            rank=rank,
            dense_rank=dense_rank,
            sparse_rank=sparse_rank,
            dense_score=dense_score,
            sparse_score=sparse_score,
            rrf_score=rrf_score,
        )
        for rank, (
            rrf_score,
            _,
            _,
            hit,
            dense_rank,
            sparse_rank,
            dense_score,
            sparse_score,
        ) in enumerate(combined[:top_k], start=1)
    )


class PolicyRetrievalService:
    """Use existing indexes and refuse to combine incompatible active corpora."""

    def __init__(
        self,
        dense_index: DensePolicyIndex,
        sparse_index: SparsePolicyIndex,
        config: HybridSearchConfig | None = None,
    ) -> None:
        if dense_index.alias == sparse_index.alias:
            raise ValueError("Dense and sparse retrieval require distinct Qdrant aliases")
        self.dense_index = dense_index
        self.sparse_index = sparse_index
        self.config = config or HybridSearchConfig()

    @property
    def embedder(self) -> DenseEmbedder:
        """Expose the existing dense spec used by canonical RAG snapshot validation."""
        return self.dense_index.embedder

    @staticmethod
    def _filters(request: PolicySearchRequest) -> PolicySearchFilters:
        return PolicySearchFilters(
            category=request.category,
            document_id=request.document_id,
            version=request.version,
        )

    @staticmethod
    def _verify_filters(
        filters: PolicySearchFilters,
        request: PolicySearchRequest,
        *,
        branch: Literal["dense", "sparse"],
    ) -> None:
        if filters != PolicyRetrievalService._filters(request):
            raise HybridRetrievalError(
                "filter_mismatch",
                "Retrieval branch did not preserve the requested document filters",
                branch=branch,
            )

    @staticmethod
    def _verify_filter_match(
        chunk: PolicyChunk,
        request: PolicySearchRequest,
        *,
        branch: Literal["dense", "sparse"],
    ) -> None:
        metadata = chunk.metadata
        if (
            request.category is not None and metadata.category != request.category
            or request.document_id is not None and metadata.document_id != request.document_id
            or request.version is not None and metadata.version != request.version
        ):
            raise HybridRetrievalError(
                "filter_mismatch",
                "Retrieval branch returned a passage outside the requested filters",
                branch=branch,
            )

    @staticmethod
    def _validate_sparse_hit(
        hit: SparsePolicyHit,
        active: dict[str, PolicyChunk],
        request: PolicySearchRequest,
    ) -> PolicyHit:
        chunk = active.get(hit.passage_id)
        if chunk is None:
            raise HybridRetrievalError(
                "passage_mismatch",
                "Sparse result references a passage outside the active corpus",
                branch="sparse",
            )
        metadata = chunk.metadata
        if (
            hit.text != chunk.text
            or hit.document_id != metadata.document_id
            or hit.document_name != metadata.document_name
            or hit.source != metadata.source
            or hit.version != metadata.version
            or hit.section_id != metadata.section_id
            or hit.page_number != metadata.page_number
            or hit.citation != citation_for(chunk)
        ):
            raise HybridRetrievalError(
                "passage_mismatch",
                "Sparse result metadata differs from the active canonical passage",
                branch="sparse",
            )
        PolicyRetrievalService._verify_filter_match(chunk, request, branch="sparse")
        return PolicyHit(
            score=hit.score,
            chunk=chunk,
            citation=citation_for(chunk),
            rank=hit.rank,
            sparse_rank=hit.rank,
            sparse_score=hit.score,
        )

    @staticmethod
    def _validate_dense_hits(
        hits: tuple[PolicyHit, ...],
        active: dict[str, PolicyChunk],
        request: PolicySearchRequest,
    ) -> tuple[PolicyHit, ...]:
        validated = []
        for rank, hit in enumerate(hits, start=1):
            passage_id = hit.chunk.metadata.chunk_id
            if active.get(passage_id) != hit.chunk or hit.citation != citation_for(hit.chunk):
                raise HybridRetrievalError(
                    "passage_mismatch",
                    "Dense result differs from the active canonical passage",
                    branch="dense",
                )
            if hit.rank != rank or hit.dense_rank != rank:
                raise HybridRetrievalError(
                    "branch_result_invalid",
                    "Dense result ranks are missing or inconsistent",
                    branch="dense",
                )
            PolicyRetrievalService._verify_filter_match(hit.chunk, request, branch="dense")
            validated.append(hit)
        return tuple(validated)

    def _verify_corpus_unchanged(self, registry_path: Path, expected: str) -> None:
        if corpus_fingerprint(read_active_chunks(registry_path)) != expected:
            raise HybridRetrievalError(
                "corpus_mismatch",
                "Active source corpus changed during retrieval; retry the question",
                branch="hybrid",
            )

    def search(
        self,
        registry_path: Path,
        request: PolicySearchRequest,
        *,
        method: RetrievalMode = "hybrid",
    ) -> PolicySearchResponse:
        """Search one or both branches under identical filters and a stable corpus."""
        if method not in {"dense", "sparse", "hybrid"}:
            raise ValueError("method must be dense, sparse or hybrid")
        chunks = read_active_chunks(registry_path)
        if not chunks:
            raise ValueError("No active passages to search")
        active = {chunk.metadata.chunk_id: chunk for chunk in chunks}
        corpus_snapshot = corpus_fingerprint(chunks)
        canonical_snapshot = snapshot_fingerprint(chunks, self.embedder.spec)
        expected_filters = self._filters(request)

        if method in {"dense", "hybrid"}:
            dense_request = request.model_copy(
                update={
                    "k": request.k if method == "dense"
                    else self.config.dense_candidates
                }
            )
            try:
                dense_response = self.dense_index.search(registry_path, dense_request)
            except ValueError as error:
                raise HybridRetrievalError(
                    "branch_failure",
                    "Dense retrieval rejected the request or its active snapshot",
                    branch="dense",
                ) from error
            if dense_response.query != request.query:
                raise HybridRetrievalError(
                    "branch_result_invalid",
                    "Dense retrieval changed the original query text",
                    branch="dense",
                )
            self._verify_filters(dense_response.filters, request, branch="dense")
            if (
                dense_response.snapshot != canonical_snapshot
                or dense_response.dense_snapshot != canonical_snapshot
                or dense_response.embedding != self.embedder.spec
                or dense_response.dense_embedding != self.embedder.spec
            ):
                raise HybridRetrievalError(
                    "snapshot_mismatch",
                    "Dense snapshot differs from the expected active source snapshot",
                    branch="dense",
                )
            if dense_response.corpus_snapshot != corpus_snapshot:
                raise HybridRetrievalError(
                    "corpus_mismatch",
                    "Dense result belongs to a different logical source corpus",
                    branch="dense",
                )
            dense_hits = self._validate_dense_hits(
                dense_response.hits, active, dense_request
            )
        else:
            dense_response = None
            dense_hits = ()

        if method == "dense":
            self._verify_corpus_unchanged(registry_path, corpus_snapshot)
            return dense_response

        self.sparse_index.embedder.prepare()
        expected_sparse_snapshot = sparse_snapshot_fingerprint(
            chunks, self.sparse_index.embedder.spec
        )
        sparse_request = request.model_copy(
            update={
                "k": request.k if method == "sparse"
                else self.config.sparse_candidates
            }
        )
        try:
            sparse_response = self.sparse_index.search(registry_path, sparse_request)
        except ValueError as error:
            raise HybridRetrievalError(
                "branch_failure",
                "Sparse retrieval rejected the request or its active snapshot",
                branch="sparse",
            ) from error
        if sparse_response.query != request.query:
            raise HybridRetrievalError(
                "branch_result_invalid",
                "Sparse retrieval changed the original query text",
                branch="sparse",
            )
        self._verify_filters(sparse_response.filters, request, branch="sparse")
        if (
            sparse_response.snapshot != expected_sparse_snapshot
            or sparse_response.embedding != self.sparse_index.embedder.spec
        ):
            raise HybridRetrievalError(
                "snapshot_mismatch",
                "Sparse snapshot differs from the expected active source snapshot",
                branch="sparse",
            )
        if sparse_response.corpus_snapshot != corpus_snapshot:
            raise HybridRetrievalError(
                "corpus_mismatch",
                "Sparse result belongs to a different logical source corpus",
                branch="sparse",
            )
        for rank, hit in enumerate(sparse_response.hits, start=1):
            if hit.rank != rank:
                raise HybridRetrievalError(
                    "branch_result_invalid",
                    "Sparse result ranks are missing or inconsistent",
                    branch="sparse",
                )
            if hit.snapshot != expected_sparse_snapshot:
                raise HybridRetrievalError(
                    "snapshot_mismatch",
                    "Sparse passage belongs to a different branch snapshot",
                    branch="sparse",
                )
        sparse_hits = tuple(
            self._validate_sparse_hit(hit, active, sparse_request)
            for hit in sparse_response.hits
        )

        self._verify_corpus_unchanged(registry_path, corpus_snapshot)
        if method == "sparse":
            ranked_hits = tuple(
                hit.model_copy(update={"rank": rank})
                for rank, hit in enumerate(sparse_hits, start=1)
            )
            return PolicySearchResponse(
                query=request.query,
                method="sparse",
                snapshot=canonical_snapshot,
                embedding=self.embedder.spec,
                hits=ranked_hits,
                filters=expected_filters,
                corpus_snapshot=corpus_snapshot,
                sparse_snapshot=sparse_response.snapshot,
                sparse_embedding=sparse_response.embedding,
            )

        fused_hits = reciprocal_rank_fusion(
            dense_hits,
            sparse_hits,
            rrf_constant=self.config.rrf_constant,
            top_k=request.k,
        )
        return PolicySearchResponse(
            query=request.query,
            method="hybrid",
            snapshot=canonical_snapshot,
            embedding=self.embedder.spec,
            hits=fused_hits,
            filters=expected_filters,
            corpus_snapshot=corpus_snapshot,
            dense_snapshot=dense_response.snapshot,
            sparse_snapshot=sparse_response.snapshot,
            dense_embedding=dense_response.embedding,
            sparse_embedding=sparse_response.embedding,
            rrf_constant=self.config.rrf_constant,
        )
