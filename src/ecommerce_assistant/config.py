"""Validated configuration without API calls, model loading, or filesystem writes."""

from pathlib import Path
from typing import Literal

from pydantic import Field, HttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read environment variables before the optional UTF-8 .env file."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    groq_api_key: SecretStr | None = None
    groq_model: str = Field(default="openai/gpt-oss-20b", min_length=1)
    groq_temperature: float = Field(default=0, ge=0, le=2)
    groq_response_language: Literal["auto", "fr", "en"] = "auto"
    groq_max_tokens: int = Field(default=2048, gt=0)
    groq_timeout_seconds: float = Field(default=60, gt=0)
    groq_max_attempts: int = Field(default=2, ge=1, le=3)
    groq_retry_delay_seconds: float = Field(default=0.25, ge=0, le=5)
    rag_context_max_chars: int = Field(default=12000, ge=256, le=100000)
    rag_diagnostics_enabled: bool = False
    qdrant_url: HttpUrl = HttpUrl("http://localhost:6333")
    qdrant_local_path: Path | None = None
    mcp_timeout_seconds: float = Field(default=90, gt=0, le=300)
    qdrant_collection: str = Field(default="synthetic_policies", pattern=r"^[a-z][a-z0-9_]{0,63}$")
    qdrant_timeout_seconds: float = Field(default=30, gt=0)
    dense_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2", min_length=1)
    dense_model_revision: str = Field(
        default="1110a243fdf4706b3f48f1d95db1a4f5529b4d41", pattern=r"^[0-9a-f]{40}$"
    )
    dense_dimension: int = Field(default=384, gt=0)
    dense_max_sequence_length: int = Field(default=256, gt=0)
    embedding_device: str = "cpu"
    embedding_batch_size: int = Field(default=16, gt=0, le=256)
    model_cache: Path = Path(".cache/models")
    sparse_model: str = Field(default="Qdrant/bm25", min_length=1)
    reranker_model: str = Field(
        default="cross-encoder/ms-marco-MiniLM-L6-v2", min_length=1
    )
    reranker_revision: str = Field(
        default="233902d25c440f23af6f7d6e94d2946bac0bee0a", pattern=r"^[0-9a-f]{40}$"
    )
    reranker_max_tokens: int = Field(default=512, ge=16, le=512)
    reranker_candidates: int = Field(default=20, ge=1, le=100)
    reranker_batch_size: int = Field(default=8, ge=1, le=64)
    rewrite_timeout_seconds: float = Field(default=15, gt=0, le=60)
    sqlite_path: Path = Path("data/processed/olist/olist.sqlite3")
    policies_manifest: Path = Path("data/policies/manifest.json")
    policies_registry: Path = Path("data/processed/policies/registry.sqlite3")
    chunk_size: int = Field(default=1000, gt=0)
    chunk_overlap: int = Field(default=150, ge=0)
    chunk_separators: tuple[str, ...] = ("\n\n", "\n", " ", "")
    retrieval_k: int = Field(default=5, ge=1, le=100)
    sql_max_rows: int = Field(default=100, ge=1, le=10000)
    sql_timeout_seconds: float = Field(default=5, gt=0)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @model_validator(mode="after")
    def validate_chunk_overlap(self) -> "Settings":
        """Reject overlap that would prevent a chunker from advancing."""
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        if not self.chunk_separators or self.chunk_separators[-1] != "":
            raise ValueError("chunk_separators must end with an empty character fallback")
        return self
