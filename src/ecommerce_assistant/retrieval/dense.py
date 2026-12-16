"""Immutable Qdrant snapshots with an atomic active alias and live registry checks."""

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, StrictInt
from qdrant_client import QdrantClient, models

from ecommerce_assistant.embeddings.dense import DenseEmbedder, EmbeddingSpec, validate_vectors
from ecommerce_assistant.embeddings.sparse import SparseEmbeddingSpec
from ecommerce_assistant.ingestion.chunking import PolicyChunk
from ecommerce_assistant.ingestion.policies import PolicyCategory
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.retrieval.filters import policy_metadata_filter
from ecommerce_assistant.retrieval.snapshot import corpus_fingerprint
from ecommerce_assistant.retrieval.traces import RerankingTrace, RewriteTrace

OWNER = "ecommerce-assistant/dense-v2"
RetrievalMethod = Literal["dense", "sparse", "hybrid", "hybrid_reranked"]


class PolicySearchRequest(BaseModel):
    """Explicit retrieval limits and metadata filters; no arbitrary filter expressions."""

    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)
    query: str = Field(min_length=1, max_length=4096)
    k: int = Field(default=5, ge=1, le=100)
    category: PolicyCategory | None = None
    document_id: str | None = Field(default=None, min_length=1)
    version: str | None = Field(default=None, min_length=1)


class PolicySearchFilters(BaseModel):
    """Echo the allowlisted filters used by a retrieval branch."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    category: PolicyCategory | None = None
    document_id: str | None = None
    version: str | None = None


class PolicyHit(BaseModel):
    """Retrieved evidence with method-specific scores and optional fusion trace."""

    score: FiniteFloat
    chunk: PolicyChunk
    citation: str
    rank: StrictInt | None = Field(default=None, ge=1)
    dense_rank: StrictInt | None = Field(default=None, ge=1)
    sparse_rank: StrictInt | None = Field(default=None, ge=1)
    dense_score: FiniteFloat | None = None
    sparse_score: FiniteFloat | None = None
    rrf_score: FiniteFloat | None = None
    pre_rerank_rank: StrictInt | None = Field(default=None, ge=1)
    cross_encoder_score: FiniteFloat | None = None


class PolicySearchResponse(BaseModel):
    """Canonical evidence plus the exact corpus and branch snapshot provenance."""

    query: str
    method: RetrievalMethod = "dense"
    snapshot: str
    embedding: EmbeddingSpec
    hits: tuple[PolicyHit, ...]
    filters: PolicySearchFilters = Field(default_factory=PolicySearchFilters)
    corpus_snapshot: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    dense_snapshot: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    sparse_snapshot: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    dense_embedding: EmbeddingSpec | None = None
    sparse_embedding: SparseEmbeddingSpec | None = None
    rrf_constant: int | None = Field(default=None, ge=1)
    reranking: RerankingTrace | None = None
    rewrite: RewriteTrace | None = None
    retrieval_ms: FiniteFloat | None = Field(default=None, ge=0)


def snapshot_fingerprint(chunks: tuple[PolicyChunk, ...], spec: EmbeddingSpec) -> str:
    """Bind exact text, provenance and embedding model to a content-addressed index."""
    payload = {"owner": OWNER, "embedding": spec.model_dump(),
               "chunks": [chunk.model_dump(mode="json") for chunk in sorted(
                   chunks, key=lambda c: c.metadata.chunk_id
               )]}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def citation_for(chunk: PolicyChunk) -> str:
    """Render a stable human-readable location without fabricating PDF pages."""
    metadata = chunk.metadata
    location = metadata.section_id or (
        f"page {metadata.page_number}" if metadata.page_number is not None else "text"
    )
    return (f"{metadata.document_name}, v{metadata.version}, {location}, "
            f"lines {metadata.start_line}–{metadata.end_line} [{metadata.chunk_id}]")


class DensePolicyIndex:
    """Build a complete collection before switching the alias; never delete collections."""

    def __init__(self, client: QdrantClient, embedder: DenseEmbedder, alias: str) -> None:
        self.client = client
        self.embedder = embedder
        self.alias = alias

    def _target(self) -> str | None:
        targets = {entry.alias_name: entry.collection_name
                   for entry in self.client.get_aliases().aliases}
        return targets.get(self.alias)

    def _name(self, snapshot: str) -> str:
        return f"{self.alias}__dense_{snapshot}"

    def _payload(self, chunk: PolicyChunk, snapshot: str) -> dict:
        return {**chunk.model_dump(mode="json"), "owner": OWNER,
                "snapshot": snapshot, "embedding": self.embedder.spec.model_dump()}

    def _records(self, collection: str) -> dict[str, dict]:
        records = {}
        offset = None
        while True:
            page, offset = self.client.scroll(collection_name=collection, limit=128,
                                               offset=offset, with_payload=True, with_vectors=False)
            for point in page:
                records[str(point.id)] = point.payload or {}
            if offset is None:
                return records

    def _check_shape(self, collection: str) -> None:
        vectors = self.client.get_collection(collection).config.params.vectors
        if (not isinstance(vectors, dict) or set(vectors) != {"dense"}
                or vectors["dense"].size != self.embedder.spec.dimension
                or vectors["dense"].distance != models.Distance.COSINE):
            raise ValueError("Existing collection has an incompatible vector schema")

    def _verify_snapshot(self, collection: str, chunks: tuple[PolicyChunk, ...],
                         snapshot: str) -> None:
        """Check all IDs and payloads, including points excluded by query filters."""
        self._check_shape(collection)
        expected = {chunk.metadata.chunk_id: self._payload(chunk, snapshot) for chunk in chunks}
        if self._records(collection) != expected:
            raise ValueError("Index differs from the active source snapshot; audit the collection")

    def synchronize(self, registry_path: Path) -> dict:
        """Reconcile the complete active snapshot, recovering unpublished partial builds."""
        chunks = read_active_chunks(registry_path)
        if not chunks:
            raise ValueError("No active passages to index")
        snapshot = snapshot_fingerprint(chunks, self.embedder.spec)
        collection = self._name(snapshot)
        physical_names = {item.name for item in self.client.get_collections().collections}
        if self.alias in physical_names:
            raise ValueError(
                "Configured alias is already a physical collection; choose a new alias"
            )
        previous_target = self._target()
        if previous_target and not previous_target.startswith(f"{self.alias}__dense_"):
            raise ValueError("Refusing to replace an alias owned by another index")
        expected = {chunk.metadata.chunk_id: self._payload(chunk, snapshot) for chunk in chunks}
        records = {}
        if collection in physical_names:
            self._check_shape(collection)
            records = self._records(collection)
            if any(point_id not in expected or expected[point_id] != payload
                   for point_id, payload in records.items()):
                raise ValueError("Existing snapshot contains unexpected or modified payloads")
        missing = [chunk for chunk in chunks if chunk.metadata.chunk_id not in records]
        if missing and previous_target == collection:
            raise ValueError("Active snapshot is incomplete; refusing to modify it during searches")
        if missing:
            vectors = self.embedder.encode([chunk.text for chunk in missing])
            validate_vectors(vectors, len(missing), self.embedder.spec.dimension)
            if collection not in physical_names:
                self.client.create_collection(collection_name=collection, vectors_config={
                    "dense": models.VectorParams(size=self.embedder.spec.dimension,
                                                 distance=models.Distance.COSINE)
                })
            self.client.upsert(collection_name=collection, wait=True, points=[
                models.PointStruct(id=chunk.metadata.chunk_id, vector={"dense": vector},
                                   payload=expected[chunk.metadata.chunk_id])
                for chunk, vector in zip(missing, vectors, strict=True)
            ])
        if self._records(collection) != expected:
            raise ValueError("Snapshot verification failed; alias has not been switched")
        if snapshot_fingerprint(read_active_chunks(registry_path), self.embedder.spec) != snapshot:
            raise ValueError("Registry changed during indexing; retry synchronization")
        changed = previous_target != collection
        if changed:
            operations = []
            if previous_target:
                operations.append(models.DeleteAliasOperation(delete_alias=models.DeleteAlias(
                    alias_name=self.alias
                )))
            operations.append(models.CreateAliasOperation(create_alias=models.CreateAlias(
                collection_name=collection, alias_name=self.alias
            )))
            self.client.update_collection_aliases(change_aliases_operations=operations)
        return {"status": "ok", "alias": self.alias, "collection": collection,
                "snapshot": snapshot, "active_chunks": len(chunks),
                "embedded_chunks": len(missing), "alias_switched": changed,
                "embedding": self.embedder.spec.model_dump(),
                "scope": "Dense retrieval only; historical snapshot collections retained"}

    def search(self, registry_path: Path, request: PolicySearchRequest) -> PolicySearchResponse:
        """Reject stale indexes and return evidence from the current registry only."""
        chunks = read_active_chunks(registry_path)
        active = {chunk.metadata.chunk_id: chunk for chunk in chunks}
        snapshot = snapshot_fingerprint(chunks, self.embedder.spec)
        collection = self._name(snapshot)
        if self._target() != collection:
            raise ValueError("Index is missing or stale; run scripts/index_policies.py")
        self._verify_snapshot(collection, chunks, snapshot)
        vectors = self.embedder.encode([request.query])
        validate_vectors(vectors, 1, self.embedder.spec.dimension)
        points = self.client.query_points(
            collection_name=collection, query=vectors[0], using="dense", limit=request.k,
            query_filter=policy_metadata_filter(
                category=request.category, document_id=request.document_id,
                version=request.version,
            ),
            with_payload=True,
        ).points
        hits = []
        for rank, point in enumerate(points, start=1):
            chunk = active.get(str(point.id))
            if chunk is None or point.payload != self._payload(chunk, snapshot):
                raise ValueError("Retrieved passage differs from the active source snapshot")
            hits.append(PolicyHit(
                score=point.score, chunk=chunk, citation=citation_for(chunk),
                rank=rank, dense_rank=rank, dense_score=point.score,
            ))
        if (self._target() != collection
                or snapshot_fingerprint(read_active_chunks(registry_path), self.embedder.spec)
                != snapshot):
            raise ValueError("Active sources changed during retrieval; retry the question")
        self._verify_snapshot(collection, chunks, snapshot)
        return PolicySearchResponse(
            query=request.query,
            snapshot=snapshot,
            embedding=self.embedder.spec,
            hits=tuple(hits),
            filters=PolicySearchFilters(
                category=request.category,
                document_id=request.document_id,
                version=request.version,
            ),
            corpus_snapshot=corpus_fingerprint(chunks),
            dense_snapshot=snapshot,
            dense_embedding=self.embedder.spec,
        )
