"""Lazy LangChain/Groq adapter, strict transport schema and sanitized failures."""

from dataclasses import dataclass
from typing import Literal, Protocol

from langchain_core.exceptions import OutputParserException
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.runnables import Runnable
from pydantic import BaseModel, ConfigDict, ValidationError

from ecommerce_assistant.config import Settings
from ecommerce_assistant.rag.answers import CitationValidationError, citation_from_passage_id
from ecommerce_assistant.rag.models import AnswerDraft, CitationFailureCode, GenerationMetadata
from ecommerce_assistant.rag.prompts import context_json, documentary_prompt
from ecommerce_assistant.retrieval.dense import PolicySearchResponse

# langchain-groq 1.2.1 silently drops strict=True for other model names.
# Keep this tested capability set explicit rather than silently weakening the contract.
STRICT_MODELS = frozenset({"openai/gpt-oss-20b", "openai/gpt-oss-120b"})


class TransportCitation(BaseModel):
    """Explicit complete-passage selection; no model-retyped quote or metadata."""

    model_config = ConfigDict(extra="forbid")
    passage_id: str


class TransportDraft(BaseModel):
    """No defaults or schema constraints unsupported by strict structured outputs."""

    model_config = ConfigDict(extra="forbid")
    status: Literal["answered", "insufficient_context"]
    text: str
    citations: list[TransportCitation]
    abstention_reason: str | None

    def to_draft(self, retrieval: PolicySearchResponse) -> AnswerDraft:
        """Resolve selected passages and then apply the unchanged application contract."""
        references = tuple(citation_from_passage_id(c.passage_id, retrieval)
                           for c in self.citations)
        return AnswerDraft(
            status=self.status, text=self.text, abstention_reason=self.abstention_reason,
            citations=references,
        )


@dataclass(frozen=True)
class ProviderResult:
    """Untrusted draft plus only allowlisted token counts, not raw SDK objects."""

    draft: AnswerDraft
    input_tokens: int | None = None
    output_tokens: int | None = None


class DraftProvider(Protocol):
    """Injectable generation boundary for offline orchestration tests."""

    def generate(self, question: str, retrieval: PolicySearchResponse) -> ProviderResult:
        """Return a draft that must still pass canonical application assembly."""
        ...


class ProviderFailure(Exception):
    """A safe category only; raw provider exception text is never exposed."""

    def __init__(self, kind: str, *, input_tokens: int | None = None,
                 output_tokens: int | None = None,
                 diagnostic_code: CitationFailureCode | None = None) -> None:
        # Validate the category against the same finite vocabulary used by output metadata.
        validated = GenerationMetadata(
            provider="groq", model="", prompt_version="", attempts=0, failure_kind=kind,
        )
        self.kind = validated.failure_kind
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.diagnostic_code = diagnostic_code
        super().__init__(self.kind)


class GroqDraftProvider:
    """Create the client on first use; SDK retries disabled, orchestration owns the budget."""

    def __init__(self, settings: Settings, *, chat_model: BaseChatModel | None = None) -> None:
        self.settings = settings
        self._chat_model = chat_model
        self._chain = None

    def _get_chain(self) -> Runnable:
        if self._chain is None:
            if self.settings.groq_model not in STRICT_MODELS:
                raise ProviderFailure("configuration")
            if (self._chat_model is not None
                    and getattr(self._chat_model, "model_name", None) != self.settings.groq_model):
                raise ProviderFailure("configuration")
            if self._chat_model is None:
                if (self.settings.groq_api_key is None
                        or not self.settings.groq_api_key.get_secret_value().strip()):
                    raise ProviderFailure("configuration")
                try:
                    from langchain_groq import ChatGroq
                except ImportError:
                    raise ProviderFailure("configuration") from None
                self._chat_model = ChatGroq(
                    api_key=self.settings.groq_api_key, model=self.settings.groq_model,
                    temperature=self.settings.groq_temperature,
                    max_tokens=self.settings.groq_max_tokens,
                    timeout=self.settings.groq_timeout_seconds, max_retries=0,
                )
            structured = self._chat_model.with_structured_output(
                TransportDraft, method="json_schema", strict=True, include_raw=True,
            )
            self._chain = documentary_prompt(
                response_language=self.settings.groq_response_language
            ) | structured
        return self._chain

    def generate(self, question: str, retrieval: PolicySearchResponse) -> ProviderResult:
        """Execute the LangChain prompt/structured parser without sending trace telemetry."""
        if self._chat_model is None and (
            self.settings.groq_api_key is None
            or not self.settings.groq_api_key.get_secret_value().strip()
        ):
            raise ProviderFailure("configuration")
        try:
            from groq import APIConnectionError, APIStatusError, APITimeoutError
        except ImportError:
            raise ProviderFailure("configuration") from None
        from langsmith import tracing_context

        try:
            with tracing_context(enabled=False):
                result = self._get_chain().invoke({
                    "question": question, "context": context_json(retrieval),
                }, config={"callbacks": []})
            usage = getattr(result.get("raw"), "usage_metadata", None) or {}

            def count(name: str) -> int | None:
                value = usage.get(name)
                return value if type(value) is int and value >= 0 else None

            if result.get("parsing_error") is not None or result.get("parsed") is None:
                raise ProviderFailure("format", input_tokens=count("input_tokens"),
                                      output_tokens=count("output_tokens"))
            parsed = result["parsed"]
            try:
                transport = TransportDraft.model_validate(parsed.model_dump())
                draft = transport.to_draft(retrieval)
            except CitationValidationError as error:
                raise ProviderFailure("provenance", input_tokens=count("input_tokens"),
                                      output_tokens=count("output_tokens"),
                                      diagnostic_code=error.code) from None
            except ValidationError:
                raise ProviderFailure("format", input_tokens=count("input_tokens"),
                                      output_tokens=count("output_tokens")) from None
            return ProviderResult(draft, count("input_tokens"), count("output_tokens"))
        except APITimeoutError:
            raise ProviderFailure("timeout") from None
        except APIConnectionError:
            raise ProviderFailure("network") from None
        except APIStatusError as error:
            status = error.status_code
            kind = ("authentication" if status in {401, 403} else "quota" if status == 429
                    else "server" if status >= 500 else "request")
            raise ProviderFailure(kind) from None
        except (ValidationError, OutputParserException, TypeError, ValueError):
            raise ProviderFailure("format") from None
