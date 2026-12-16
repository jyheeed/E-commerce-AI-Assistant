"""Execution provenance for optional rewriting and cross-encoder reranking."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, StrictInt


class RerankerSpec(BaseModel):
    """Pinned model and inference runtime, independent of index fingerprints."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    model_id: str
    revision: str = Field(pattern=r"^[0-9a-f]{40}$")
    max_tokens: StrictInt = Field(ge=16, le=512)
    sentence_transformers_version: str
    torch_version: str
    transformers_version: str
    tokenizers_version: str
    device: Literal["cpu"] = "cpu"
    score_kind: Literal["uncalibrated_logit"] = "uncalibrated_logit"


class RerankingTrace(BaseModel):
    """Measured complete reranking call, including first local model load."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    spec: RerankerSpec
    candidate_count: StrictInt = Field(ge=0)
    latency_ms: FiniteFloat = Field(ge=0)


class RewriteTrace(BaseModel):
    """Original question and effective query with sanitized fallback diagnostics."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    original_query: str
    rewritten_query: str
    status: Literal["disabled", "rewritten", "unchanged", "fallback"]
    model: str | None = None
    latency_ms: FiniteFloat = Field(default=0, ge=0)
    error: Literal[
        "api_not_authorized", "configuration", "invalid_output", "provider_failure"
    ] | None = None
