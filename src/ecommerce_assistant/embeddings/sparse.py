"""Lazy FastEmbed BM25 encoder and its content-addressable model contract."""

import hashlib
import struct
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, StrictInt, model_validator

from ecommerce_assistant.config import Settings

FASTEMBED_VERSION = "0.9.1"
SPARSE_MODEL_ID = "Qdrant/bm25"


class SparseEmbeddingSpec(BaseModel):
    """BM25 algorithm, package versions and downloaded analyzer files."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    model_id: Literal["Qdrant/bm25"] = SPARSE_MODEL_ID
    fastembed_version: Literal["0.9.1"] = FASTEMBED_VERSION
    mmh3_version: str = Field(min_length=1)
    stemmer_version: str = Field(min_length=1)
    model_artifact_sha256: str | None = Field(
        default=None, pattern=r"^[0-9a-f]{64}$"
    )
    language: Literal["english"] = "english"
    k: float = Field(default=1.2, gt=0)
    b: float = Field(default=0.75, ge=0, le=1)
    average_document_length: float = Field(default=256, gt=0)
    token_max_length: int = Field(default=40, gt=0)
    idf_modifier: Literal["idf"] = "idf"


class SparseEmbeddingVector(BaseModel):
    """Validated sparse coordinates; indices are sorted for Qdrant."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    indices: tuple[StrictInt, ...] = Field(min_length=1)
    values: tuple[FiniteFloat, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_coordinates(self) -> "SparseEmbeddingVector":
        if len(self.indices) != len(self.values):
            raise ValueError("Sparse vector indices and values must have equal lengths")
        if len(set(self.indices)) != len(self.indices):
            raise ValueError("Sparse vector indices must be unique")
        if tuple(sorted(self.indices)) != self.indices:
            raise ValueError("Sparse vector indices must be sorted")
        if any(index < 0 or index > 0xFFFFFFFF for index in self.indices):
            raise ValueError("Sparse vector indices must fit an unsigned 32-bit integer")
        if any(value <= 0 or value > 3.402823466e38 for value in self.values):
            raise ValueError("Sparse vector weights must be positive finite float32 values")
        return self


class SparseEmbedder(Protocol):
    """Injectable interface shared by the FastEmbed service and offline tests."""

    spec: SparseEmbeddingSpec

    def prepare(self) -> None:
        """Load the configured analyzer and identify its cached model files."""
        ...

    def encode_passages(self, texts: list[str]) -> list[SparseEmbeddingVector]:
        """Encode document passages."""
        ...

    def encode_query(self, query: str) -> SparseEmbeddingVector:
        """Encode one query with the model's query-specific method."""
        ...


def _vector_from_fastembed(embedding: object) -> SparseEmbeddingVector:
    """Normalize FastEmbed arrays while rejecting malformed coordinates."""
    raw_indices = getattr(embedding, "indices", None)
    raw_values = getattr(embedding, "values", None)
    if raw_indices is None or raw_values is None:
        raise ValueError("FastEmbed returned a sparse embedding without coordinates")
    try:
        indices = tuple(raw_indices)
        values = tuple(raw_values)
    except TypeError as exc:
        raise ValueError("FastEmbed returned non-iterable sparse coordinates") from exc
    if len(indices) != len(values):
        raise ValueError("FastEmbed returned mismatched sparse coordinate lengths")

    pairs: list[tuple[int, float]] = []
    for raw_index, raw_value in zip(indices, values, strict=True):
        index = int(raw_index)
        if isinstance(raw_index, bool) or index != raw_index:
            raise ValueError("FastEmbed returned a non-integer sparse index")
        pairs.append((index, float(raw_value)))
    pairs.sort(key=lambda pair: pair[0])
    return SparseEmbeddingVector(
        indices=tuple(index for index, _ in pairs),
        values=tuple(value for _, value in pairs),
    )


def validate_sparse_vectors(
    vectors: list[SparseEmbeddingVector], expected_count: int
) -> None:
    """Reject missing or non-sparse encoder outputs before index writes."""
    if len(vectors) != expected_count:
        raise ValueError("Sparse embedding count does not match input count")
    if any(not isinstance(vector, SparseEmbeddingVector) for vector in vectors):
        raise ValueError("Encoder returned an invalid sparse vector")


def sparse_vector_sha256(vector: SparseEmbeddingVector) -> str:
    """Hash Qdrant's float32 representation for stored-vector integrity checks."""
    digest = hashlib.sha256()
    for index, value in zip(vector.indices, vector.values, strict=True):
        try:
            digest.update(struct.pack("!I", index))
            digest.update(struct.pack("!f", value))
        except (OverflowError, struct.error) as exc:
            raise ValueError("Sparse vector cannot be represented by Qdrant") from exc
    return digest.hexdigest()


class FastEmbedSparseEmbedder:
    """Lazily load pinned FastEmbed BM25 using only the local cache by default."""

    def __init__(self, settings: Settings, *, allow_download: bool = False) -> None:
        if settings.sparse_model != SPARSE_MODEL_ID:
            raise ValueError(f"Only {SPARSE_MODEL_ID} is supported for R11a")
        try:
            fastembed_version = version("fastembed")
            mmh3_version = version("mmh3")
            stemmer_version = version("py-rust-stemmers")
        except PackageNotFoundError as exc:
            raise RuntimeError(
                'Install the optional dependency with `pip install -e ".[sparse]"`'
            ) from exc
        if fastembed_version != FASTEMBED_VERSION:
            raise RuntimeError(
                f"R11a requires fastembed=={FASTEMBED_VERSION}, found {fastembed_version}"
            )
        self.spec = SparseEmbeddingSpec(
            fastembed_version=fastembed_version,
            mmh3_version=mmh3_version,
            stemmer_version=stemmer_version,
        )
        self.cache_dir = settings.model_cache / "fastembed"
        self.allow_download = allow_download
        self._model: Any | None = None

    def _load(self) -> Any:
        if self._model is None:
            from fastembed import SparseTextEmbedding

            self._model = SparseTextEmbedding(
                model_name=self.spec.model_id,
                cache_dir=str(self.cache_dir),
                local_files_only=not self.allow_download,
                k=self.spec.k,
                b=self.spec.b,
                avg_len=self.spec.average_document_length,
                language=self.spec.language,
                token_max_length=self.spec.token_max_length,
            )
        return self._model

    @staticmethod
    def _model_artifact_sha256(model: Any) -> str:
        """Fingerprint the exact cached BM25 files, including its stopword lists."""
        try:
            model_directory = Path(model.model._model_dir)
        except (AttributeError, TypeError) as exc:
            raise RuntimeError("FastEmbed did not expose its resolved model directory") from exc
        if not model_directory.is_dir():
            raise RuntimeError("FastEmbed model directory is unavailable")
        files = sorted(path for path in model_directory.rglob("*") if path.is_file())
        if not files:
            raise RuntimeError("FastEmbed model directory contains no files")

        digest = hashlib.sha256()
        for path in files:
            digest.update(path.relative_to(model_directory).as_posix().encode("utf-8"))
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
        return digest.hexdigest()

    def prepare(self) -> None:
        """Load once and bind the actual cached analyzer files to the snapshot."""
        if self.spec.model_artifact_sha256 is None:
            model = self._load()
            artifact_hash = self._model_artifact_sha256(model)
            self.spec = self.spec.model_copy(
                update={"model_artifact_sha256": artifact_hash}
            )

    def encode_passages(self, texts: list[str]) -> list[SparseEmbeddingVector]:
        if not texts:
            return []
        if any(not text.strip() for text in texts):
            raise ValueError("Cannot sparse-encode empty text")
        self.prepare()
        vectors = [_vector_from_fastembed(item) for item in self._load().embed(texts)]
        validate_sparse_vectors(vectors, len(texts))
        return vectors

    def encode_query(self, query: str) -> SparseEmbeddingVector:
        if not query.strip():
            raise ValueError("Cannot sparse-encode an empty query")
        self.prepare()
        vectors = [_vector_from_fastembed(item) for item in self._load().query_embed(query)]
        validate_sparse_vectors(vectors, 1)
        return vectors[0]
