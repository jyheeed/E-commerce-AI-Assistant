"""Provider-independent drafts and application-validated documentary answers."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.ingestion.chunking import PolicyChunk
from ecommerce_assistant.retrieval.dense import citation_for

AnswerStatus = Literal["answered", "insufficient_context", "error"]
ErrorCode = Literal["generation_unavailable", "generation_failed", "invalid_output"]
CitationFailureCode = Literal[
    "duplicate_active_id", "snapshot_mismatch", "embedding_mismatch",
    "retrieved_passage_mismatch", "unknown_citation_id", "citation_outside_retrieved_context",
    "document_id_mismatch", "document_version_mismatch", "page_or_section_mismatch",
    "excerpt_mismatch", "other_provenance_error",
]


class GenerationMetadata(BaseModel):
    """Allowlisted diagnostics; never raw provider responses, prompts or exceptions."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    provider: Literal["groq", "injected"]
    model: str
    prompt_version: str
    method: Literal["json_schema"] = "json_schema"
    attempts: int = Field(ge=0, le=3)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    failure_kind: Literal[
        "configuration", "authentication", "quota", "timeout", "network", "server",
        "request", "format", "provenance", "context_limit",
    ] | None = None
    diagnostic_code: CitationFailureCode | Literal["invalid_draft_schema"] | None = None


class CitationReference(BaseModel):
    """Untrusted citation claims from a deterministic example or a future provider."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    chunk_id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    snapshot: str = Field(pattern=r"^[0-9a-f]{64}$")
    quote: str = Field(min_length=1)
    page_number: int | None = Field(default=None, ge=1, strict=True)
    section_id: str | None = None

    @field_validator("quote")
    @classmethod
    def require_nonblank_quote(cls, value: str) -> str:
        """Preserve exact whitespace for substring matching; reject empty evidence."""
        if not value.strip():
            raise ValueError("Citation quote must contain text")
        return value


class _AnswerState(BaseModel):
    """Shared state invariants without provider exception messages or configuration."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    status: AnswerStatus
    text: str = ""
    abstention_reason: str | None = None
    error_code: ErrorCode | None = None

    def _validate_state(self, citation_count: int) -> None:
        if self.status == "answered":
            if not self.text.strip() or not citation_count:
                raise ValueError("An answered response requires text and citations")
            if self.abstention_reason is not None or self.error_code is not None:
                raise ValueError("An answered response cannot carry abstention or error state")
        else:
            if self.text or citation_count:
                raise ValueError("Abstention and error cannot carry an answer or citations")
            if self.status == "insufficient_context":
                if not self.abstention_reason or not self.abstention_reason.strip():
                    raise ValueError("Insufficient context requires an abstention reason")
                if self.error_code is not None:
                    raise ValueError("An abstention cannot carry an error code")
            elif self.error_code is None or self.abstention_reason is not None:
                raise ValueError("An error requires a code and cannot carry an abstention reason")


class AnswerDraft(_AnswerState):
    """Future structured-provider output; structural validity is not source authorization."""

    citations: tuple[CitationReference, ...] = ()

    @model_validator(mode="after")
    def validate_state(self) -> "AnswerDraft":
        """Reject contradictory states before checking any documentary claims."""
        self._validate_state(len(self.citations))
        return self


class ValidatedCitation(BaseModel):
    """Canonical retrieved passage and exact quote, populated only by the assembler."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    number: int = Field(ge=1)
    snapshot: str = Field(pattern=r"^[0-9a-f]{64}$")
    chunk: PolicyChunk
    quote: str
    display_reference: str = ""

    @model_validator(mode="after")
    def validate_evidence(self) -> "ValidatedCitation":
        """Derive display text and preserve invariants when reading serialized output."""
        if not self.quote.strip() or self.quote not in self.chunk.text:
            raise ValueError("Citation quote must match the passage exactly")
        expected = f"[{self.number}] {citation_for(self.chunk)}"
        if self.display_reference and self.display_reference != expected:
            raise ValueError("Display reference differs from canonical metadata")
        object.__setattr__(self, "display_reference", expected)
        return self


class StructuredAnswer(_AnswerState):
    """Assembler output tied to one query, snapshot and embedding specification."""

    query: str
    snapshot: str = Field(pattern=r"^[0-9a-f]{64}$")
    embedding: EmbeddingSpec
    retrieved_chunk_ids: tuple[str, ...]
    citations: tuple[ValidatedCitation, ...] = ()
    generation: GenerationMetadata | None = None

    @model_validator(mode="after")
    def validate_state(self) -> "StructuredAnswer":
        """Keep answer states consistent even when deserializing stored output."""
        self._validate_state(len(self.citations))
        if len(set(self.retrieved_chunk_ids)) != len(self.retrieved_chunk_ids):
            raise ValueError("Retrieved passage IDs must be unique")
        for number, citation in enumerate(self.citations, start=1):
            if (citation.number != number or citation.snapshot != self.snapshot
                    or citation.chunk.metadata.chunk_id not in self.retrieved_chunk_ids):
                raise ValueError("Citation is inconsistent with the answer context")
        return self
