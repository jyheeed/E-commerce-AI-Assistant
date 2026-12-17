"""Public agent answer and bounded conversation inputs; no private reasoning traces."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ecommerce_assistant.data.sql import SQLResult
from ecommerce_assistant.rag.models import StructuredAnswer

Route = Literal["DOCUMENTARY", "ANALYTICS", "HYBRID", "OUT_OF_SCOPE"]


class AgentInput(BaseModel):
    """Preserve the original request, with a bounded, separately typed history."""

    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=4096)
    history: list[dict[str, str]] = Field(default_factory=list, max_length=8)


class AgentAnswer(BaseModel):
    """SQL evidence and validated documentary citations remain separate objects."""

    model_config = ConfigDict(extra="forbid")
    question: str
    route: Route
    status: Literal["answered", "insufficient_context", "clarification", "error"]
    text: str
    documentary: StructuredAnswer | None = None
    sql: SQLResult | None = None
    tools: list[dict] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    elapsed_ms: float = 0
    mode: Literal["live", "offline_extractive"]
    synthetic_notice: str | None = None
