"""Lazy CPU CrossEncoder scoring without modifying canonical passages."""

import math
from importlib.metadata import version
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from ecommerce_assistant.config import Settings
from ecommerce_assistant.retrieval.dense import PolicySearchResponse
from ecommerce_assistant.retrieval.traces import RerankerSpec


class RerankingConfig(BaseModel):
    """Bound reranking cost; request.k controls the final result count."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    candidates: StrictInt = Field(default=20, ge=1, le=100)
    batch_size: StrictInt = Field(default=8, ge=1, le=64)


class RerankingError(RuntimeError):
    """Sanitized explicit model or inference failure; never an empty search."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class CrossEncoderReranker:
    """Use local cached weights by default and raw, uncalibrated scalar logits."""

    def __init__(
        self, settings: Settings, config: RerankingConfig | None = None, *,
        allow_download: bool = False, model_factory: Any = None,
    ) -> None:
        self.config = config or RerankingConfig(
            candidates=settings.reranker_candidates, batch_size=settings.reranker_batch_size
        )
        self.cache = settings.model_cache
        self.allow_download = allow_download
        self._factory = model_factory
        self._model = None
        self.spec = RerankerSpec(
            model_id=settings.reranker_model,
            revision=settings.reranker_revision,
            max_tokens=settings.reranker_max_tokens,
            sentence_transformers_version=version("sentence-transformers"),
            torch_version=version("torch"),
            transformers_version=version("transformers"),
            tokenizers_version=version("tokenizers"),
        )

    def _get_model(self) -> Any:
        if self._model is None:
            try:
                from torch.nn import Identity

                factory = self._factory
                if factory is None:
                    from sentence_transformers import CrossEncoder
                    factory = CrossEncoder
                model = factory(
                    self.spec.model_id, revision=self.spec.revision, device="cpu",
                    max_length=self.spec.max_tokens, cache_folder=str(self.cache),
                    local_files_only=not self.allow_download, trust_remote_code=False,
                    activation_fn=Identity(),
                )
                if model.config.num_labels != 1:
                    raise ValueError("Reranker requires a scalar head")
                self._model = model
            except Exception:
                raise RerankingError("model_unavailable") from None
        return self._model

    def rerank(self, response: PolicySearchResponse, *, question: str, top_k: int = 5
               ) -> PolicySearchResponse:
        """Score each original-question/passage pair; reject silent token truncation."""
        if type(top_k) is not int or not 1 <= top_k <= self.config.candidates:
            raise ValueError("top_k must be within the configured candidate budget")
        if len(response.hits) > self.config.candidates:
            raise ValueError("Candidate count exceeds the reranking budget")
        if not question.strip():
            raise ValueError("Reranking question must not be blank")
        if not response.hits:
            return response
        if tuple(hit.rank for hit in response.hits) != tuple(
            range(1, len(response.hits) + 1)
        ):
            raise ValueError("Candidate ranks must be contiguous and start at one")
        ids = [hit.chunk.metadata.chunk_id for hit in response.hits]
        if len(ids) != len(set(ids)):
            raise ValueError("Reranking candidates contain duplicate UUIDs")
        model = self._get_model()
        pairs = [(question, hit.chunk.text) for hit in response.hits]
        try:
            tokenized = model.tokenizer(
                [pair[0] for pair in pairs], [pair[1] for pair in pairs],
                truncation=False, padding=False,
            )["input_ids"]
            if len(tokenized) != len(pairs):
                raise ValueError("Tokenizer returned an invalid batch")
            if any(len(tokens) > self.spec.max_tokens for tokens in tokenized):
                raise RerankingError("token_limit_exceeded")
            values = model.predict(
                pairs, batch_size=self.config.batch_size, show_progress_bar=False,
                convert_to_numpy=True, apply_softmax=False,
            )
            scores = [float(value) for value in values]
            if len(scores) != len(pairs) or not all(math.isfinite(s) for s in scores):
                raise ValueError("Invalid score vector")
        except RerankingError:
            raise
        except Exception:
            raise RerankingError("inference_failed") from None
        ordered = sorted(
            zip(response.hits, scores, strict=True),
            key=lambda item: (-item[1], item[0].rank, item[0].chunk.metadata.chunk_id),
        )
        hits = tuple(
            hit.model_copy(update={
                "rank": rank, "pre_rerank_rank": hit.rank, "cross_encoder_score": score,
            })
            for rank, (hit, score) in enumerate(ordered[:top_k], start=1)
        )
        return response.model_copy(update={"hits": hits})
