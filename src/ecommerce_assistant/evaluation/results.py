"""Serializable per-query observations and development benchmarking contracts."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat

from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.embeddings.sparse import SparseEmbeddingSpec
from ecommerce_assistant.evaluation.metrics import AggregatedRankingMetrics, RankingMetrics
from ecommerce_assistant.retrieval.dense import PolicySearchResponse
from ecommerce_assistant.retrieval.traces import RerankerSpec

EVALUATION_CUTOFFS = (1, 3, 5, 10)
EvaluationVariant = Literal[
    "dense", "sparse", "hybrid", "hybrid_reranked", "hybrid_reranked_rewritten"
]
R11C_VARIANTS: tuple[EvaluationVariant, ...] = (
    "dense",
    "sparse",
    "hybrid",
    "hybrid_reranked",
    "hybrid_reranked_rewritten",
)


class QueryEvaluation(BaseModel):
    """One attempt; failures are explicit observations, never empty retrievals."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    question_id: str
    question: str
    language: str
    category: str
    question_type: str
    answerability: Literal["answerable", "unanswerable"]
    method: EvaluationVariant
    cutoffs: tuple[int, ...]
    requested_k: int = Field(ge=1)
    planned_context_k: int = Field(ge=1)
    planned_context_ids: tuple[str, ...] = ()
    status: Literal["success", "error", "not_evaluated"]
    metrics: RankingMetrics | None = None
    latency_ms: FiniteFloat | None = Field(default=None, ge=0)
    retrieval_ms: FiniteFloat | None = Field(default=None, ge=0)
    reranking_ms: FiniteFloat | None = Field(default=None, ge=0)
    rewriting_ms: FiniteFloat | None = Field(default=None, ge=0)
    rewrite_status: str | None = None
    error_code: str | None = None
    exception_type: str | None = None
    abstention_status: Literal["not_evaluated", "abstained", "answered", "error"] = "not_evaluated"
    retrieval: PolicySearchResponse | None = None


class MethodEvaluation(BaseModel):
    """Metrics cover successful answerable attempts; failures are counted separately."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    method: EvaluationVariant
    answerable_queries: int = Field(ge=0)
    successful_answerable_queries: int = Field(default=0, ge=0)
    errors: int = Field(default=0, ge=0)
    metrics: AggregatedRankingMetrics | None = None
    mean_latency_ms: FiniteFloat | None = Field(default=None, ge=0)
    median_latency_ms: FiniteFloat | None = Field(default=None, ge=0)
    p95_latency_ms: FiniteFloat | None = Field(default=None, ge=0)
    mean_retrieval_ms: FiniteFloat | None = Field(default=None, ge=0)
    mean_reranking_ms: FiniteFloat | None = Field(default=None, ge=0)
    mean_rewriting_ms: FiniteFloat | None = Field(default=None, ge=0)
    rewrite_fallbacks: int = Field(default=0, ge=0)


class RetrievalEvaluationReport(BaseModel):
    """Development-only measured run or explicitly identified deterministic fixture."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    dataset_id: str
    split: Literal["development", "test"] = "development"
    cutoffs: tuple[int, ...] = EVALUATION_CUTOFFS
    validated_question_ids: tuple[str, ...]
    answerable_questions: int = Field(ge=0)
    unanswerable_questions: int = Field(ge=0)
    excluded_pending_human_review: int = Field(ge=0)
    corpus_snapshot: str | None = None
    dense_snapshot: str | None = None
    sparse_snapshot: str | None = None
    dense_embedding: EmbeddingSpec | None = None
    sparse_embedding: SparseEmbeddingSpec | None = None
    dense_candidates: int = Field(ge=1)
    sparse_candidates: int = Field(ge=1)
    rrf_constant: int = Field(ge=1)
    latency_scope: Literal["search_call_including_first_load"] = "search_call_including_first_load"
    reranker_spec: RerankerSpec | None = None
    reranker_candidates: int | None = Field(default=None, ge=1)
    rewrite_model: str | None = None
    execution_kind: Literal["fixture", "real"] = "fixture"
    validation_status: Literal["UNVERIFIED", "MEASURED_DEVELOPMENT", "MEASURED_TEST"] = "UNVERIFIED"
    methods: tuple[MethodEvaluation, ...]
    queries: tuple[QueryEvaluation, ...] = ()
    run_metadata: dict[str, Any] = Field(default_factory=dict)
