"""Documentary generation with bounded context and mandatory canonical assembly."""

from pathlib import Path
from time import sleep

from pydantic import ValidationError

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.ingestion.chunking import PolicyChunk
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.rag.answers import CitationValidationError, assemble_answer
from ecommerce_assistant.rag.groq import DraftProvider, GroqDraftProvider, ProviderFailure
from ecommerce_assistant.rag.models import AnswerDraft, GenerationMetadata, StructuredAnswer
from ecommerce_assistant.rag.prompts import PROMPT_VERSION, context_json
from ecommerce_assistant.retrieval.advanced import AdvancedPolicyRetrievalService
from ecommerce_assistant.retrieval.dense import (
    DensePolicyIndex,
    PolicySearchRequest,
    PolicySearchResponse,
    RetrievalMethod,
)
from ecommerce_assistant.retrieval.hybrid import PolicyRetrievalService


def generate_answer(
    retrieval: PolicySearchResponse,
    *,
    active_chunks: tuple[PolicyChunk, ...],
    embedding: EmbeddingSpec,
    settings: Settings,
    provider: DraftProvider | None = None,
) -> StructuredAnswer:
    """Validate before disclosure and after generation; never return an unchecked draft.

    Inconsistent trusted retrieval raises explicitly, even for error responses.
    Provider and citation failures become error states, never insufficient_context.
    Context selection keeps a prefix of complete hits, preserving their order.
    """
    retrieval = PolicySearchResponse.model_validate(retrieval.model_dump())
    empty_draft = AnswerDraft(status="insufficient_context",
                              abstention_reason="Aucun passage documentaire disponible.")
    # Sole canonical validator, also used to authorize context before provider disclosure.
    assemble_answer(empty_draft, retrieval, active_chunks=active_chunks, embedding=embedding)
    selected = []
    for hit in retrieval.hits:
        candidate = retrieval.model_copy(update={"hits": tuple([*selected, hit])})
        if len(context_json(candidate)) + len(retrieval.query) > settings.rag_context_max_chars:
            break
        selected.append(hit)
    limited = retrieval.model_copy(update={"hits": tuple(selected)})
    injected = provider is not None and not isinstance(provider, GroqDraftProvider)
    attempts = 0

    def finish(draft: AnswerDraft, *, failure: str | None = None,
               input_tokens: int | None = None, output_tokens: int | None = None,
               diagnostic_code: str | None = None,
               ) -> StructuredAnswer:
        answer = assemble_answer(draft, limited, active_chunks=active_chunks, embedding=embedding)
        metadata = GenerationMetadata(
            provider="injected" if injected else "groq", model=settings.groq_model,
            prompt_version=PROMPT_VERSION, attempts=attempts, failure_kind=failure,
            input_tokens=input_tokens, output_tokens=output_tokens,
            diagnostic_code=diagnostic_code if settings.rag_diagnostics_enabled else None,
        )
        return answer.model_copy(update={"generation": metadata})

    if not retrieval.hits:
        return finish(empty_draft)
    if not selected:
        return finish(AnswerDraft(status="error", error_code="generation_failed"),
                      failure="context_limit")
    generator = provider if provider is not None else GroqDraftProvider(settings)
    failure = "format"
    diagnostic_code = None
    input_tokens = output_tokens = None
    for attempts in range(1, settings.groq_max_attempts + 1):
        try:
            result = generator.generate(retrieval.query, limited.model_copy(deep=True))
            try:
                return finish(result.draft, input_tokens=result.input_tokens,
                              output_tokens=result.output_tokens)
            except CitationValidationError as error:
                return finish(AnswerDraft(status="error", error_code="invalid_output"),
                              failure="provenance", input_tokens=result.input_tokens,
                              output_tokens=result.output_tokens, diagnostic_code=error.code)
        except ProviderFailure as error:
            failure = error.kind
            input_tokens, output_tokens = error.input_tokens, error.output_tokens
            diagnostic_code = error.diagnostic_code
            if failure not in {"timeout", "network", "quota", "server"}:
                break
            if attempts < settings.groq_max_attempts:
                sleep(settings.groq_retry_delay_seconds)
        except ValidationError:
            failure = "format"
            break
    code = ("generation_unavailable" if failure in {"configuration", "authentication"}
            else "invalid_output" if failure in {"format", "provenance"}
            else "generation_failed")
    return finish(AnswerDraft(status="error", error_code=code), failure=failure,
                  input_tokens=input_tokens, output_tokens=output_tokens,
                  diagnostic_code=("invalid_draft_schema" if failure == "format"
                                   else diagnostic_code))


def answer_question(
    request: PolicySearchRequest, *,
    index: DensePolicyIndex | PolicyRetrievalService | AdvancedPolicyRetrievalService,
    registry_path: Path, settings: Settings, provider: DraftProvider | None = None,
    method: RetrievalMethod = "dense", rewrite: bool = False,
) -> StructuredAnswer:
    """Use existing retrieval services and the one canonical answer-assembly pipeline."""
    if isinstance(index, AdvancedPolicyRetrievalService):
        retrieval = index.search(registry_path, request, method=method, rewrite=rewrite)
    elif rewrite:
        raise ValueError("Query rewriting requires AdvancedPolicyRetrievalService")
    elif isinstance(index, PolicyRetrievalService):
        retrieval = index.search(registry_path, request, method=method)
    elif method == "dense":
        retrieval = index.search(registry_path, request)
    else:
        raise ValueError("Sparse and hybrid methods require PolicyRetrievalService")
    answer = generate_answer(
        retrieval, active_chunks=read_active_chunks(registry_path),
        embedding=index.embedder.spec, settings=settings, provider=provider,
    )
    # Detect registry changes during provider latency using the same canonical validator.
    check = AnswerDraft(status="insufficient_context", abstention_reason="Validation finale.")
    assemble_answer(check, retrieval, active_chunks=read_active_chunks(registry_path),
                    embedding=index.embedder.spec)
    return answer
