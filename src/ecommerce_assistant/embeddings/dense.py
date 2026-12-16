"""Lazy Sentence Transformers service and reproducible embedding contract."""

import hashlib
import json
import math
from importlib.metadata import version
from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict, Field

from ecommerce_assistant.config import Settings


class EmbeddingSpec(BaseModel):
    """Model identity recorded with an index; changing it requires a new snapshot."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    model_id: str
    revision: str
    dimension: int = Field(gt=0)
    max_sequence_length: int = Field(gt=0)
    encoder_version: str
    torch_version: str
    transformers_version: str
    tokenizers_version: str
    device: str
    normalize: bool = True

    def fingerprint(self) -> str:
        """Hash canonical configuration, never a mutable model name alone."""
        return hashlib.sha256(json.dumps(self.model_dump(), sort_keys=True).encode()).hexdigest()


class DenseEmbedder(Protocol):
    """Injectable interface for real inference and offline deterministic tests."""

    spec: EmbeddingSpec

    def encode(self, texts: list[str]) -> list[list[float]]:
        """Encode passages or questions with the same pinned model."""
        ...


def validate_vectors(vectors: list[list[float]], count: int, dimension: int) -> None:
    """Reject malformed, non-finite or zero embeddings before touching the index."""
    if len(vectors) != count:
        raise ValueError("Embedding count does not match input count")
    for vector in vectors:
        if len(vector) != dimension or not all(math.isfinite(value) for value in vector):
            raise ValueError("Invalid embedding dimensions or non-finite coordinates")
        if sum(value * value for value in vector) <= 0:
            raise ValueError("Zero embeddings are unsupported for cosine search")


class SentenceTransformerEmbedder:
    """Load once per instance; use local cache unless downloading is explicitly enabled."""

    def __init__(self, settings: Settings, *, allow_download: bool = False) -> None:
        self.spec = EmbeddingSpec(
            model_id=settings.dense_model, revision=settings.dense_model_revision,
            dimension=settings.dense_dimension,
            max_sequence_length=settings.dense_max_sequence_length,
            encoder_version=version("sentence-transformers"), torch_version=version("torch"),
            transformers_version=version("transformers"), tokenizers_version=version("tokenizers"),
            device=settings.embedding_device,
        )
        self.cache = settings.model_cache
        self.batch_size = settings.embedding_batch_size
        self.allow_download = allow_download
        self._model = None

    def _load(self) -> Any:
        """Import the optional inference library only when needed; disallow remote code."""
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(
                self.spec.model_id, revision=self.spec.revision,
                cache_folder=str(self.cache), device=self.spec.device,
                local_files_only=not self.allow_download, trust_remote_code=False, token=False,
                model_kwargs={"use_safetensors": True},
            )
            dimension_method = getattr(model, "get_embedding_dimension", None)
            if dimension_method is None:
                dimension_method = model.get_sentence_embedding_dimension
            if dimension_method() != self.spec.dimension:
                raise ValueError("Configured dense dimension differs from the actual model")
            if self.spec.max_sequence_length > model.max_seq_length:
                raise ValueError("Configured token limit exceeds the model's supported limit")
            model.max_seq_length = self.spec.max_sequence_length
            self._model = model
        return self._model

    def encode(self, texts: list[str]) -> list[list[float]]:
        """Refuse silent truncation so every indexed passage is embedded in full."""
        if not texts:
            return []
        if any(not text.strip() for text in texts):
            raise ValueError("Cannot embed empty text")
        model = self._load()
        tokens = model.tokenizer(texts, truncation=False, padding=False)["input_ids"]
        if any(len(sequence) > self.spec.max_sequence_length for sequence in tokens):
            raise ValueError(
                "Text exceeds the embedding token limit; reduce CHUNK_SIZE or the query"
            )
        vectors = model.encode(
            texts, batch_size=self.batch_size, normalize_embeddings=self.spec.normalize,
            convert_to_numpy=True, precision="float32", show_progress_bar=False,
        ).tolist()
        validate_vectors(vectors, len(texts), self.spec.dimension)
        return vectors
