"""Sparse BM25 Qdrant snapshots, stale-index checks and canonical evidence."""

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, StrictInt
from qdrant_client import QdrantClient, models

from ecommerce_assistant.embeddings.sparse import (
    SparseEmbedder,
    SparseEmbeddingSpec,
    SparseEmbeddingVector,
    sparse_vector_sha256,
    validate_sparse_vectors,
)
from ecommerce_assistant.ingestion.chunking import PolicyChunk
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.retrieval.dense import (
    PolicySearchFilters,
    PolicySearchRequest,
    citation_for,
)
from ecommerce_assistant.retrieval.filters import policy_metadata_filter
from ecommerce_assistant.retrieval.snapshot import corpus_fingerprint

OWNER = "ecommerce-assistant/sparse-bm25-v1"
SPARSE_VECTOR_NAME = "bm25"


class SparsePolicyHit(BaseModel):
    """Retrieved passage and its raw BM25 score (not a probability or cosine score)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    passage_id: str
    text: str
    score: FiniteFloat
    rank: StrictInt = Field(ge=1)
    document_id: str
    document_name: str
    source: str
    version: str
    section_id: str | None
    page_number: int | None
    method: Literal["sparse_bm25"] = "sparse_bm25"
    snapshot: str
    citation: str


class SparsePolicySearchResponse(BaseModel):
    """Sparse BM25 evidence tied to the exact active-corpus snapshot."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    query: str
    method: Literal["sparse_bm25"] = "sparse_bm25"
    snapshot: str
    embedding: SparseEmbeddingSpec
    hits: tuple[SparsePolicyHit, ...]
    filters: PolicySearchFilters = Field(default_factory=PolicySearchFilters)
    corpus_snapshot: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")


def sparse_snapshot_fingerprint(
    chunks: tuple[PolicyChunk, ...], spec: SparseEmbeddingSpec
) -> str:
    """Bind all active passage content and the resolved BM25 analyzer to one snapshot."""
    if spec.model_artifact_sha256 is None:
        raise ValueError("Sparse model must be prepared before fingerprinting a snapshot")
    chunk_ids = [chunk.metadata.chunk_id for chunk in chunks]
    if len(chunk_ids) != len(set(chunk_ids)):
        raise ValueError("Active registry contains duplicate passage IDs")
    payload = {
        "owner": OWNER,
        "embedding": spec.model_dump(),
        "chunks": [
            chunk.model_dump(mode="json")
            for chunk in sorted(chunks, key=lambda item: item.metadata.chunk_id)
        ],
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


class SparsePolicyIndex:
    """Build a separate immutable sparse collection and publish it by alias."""

    def __init__(self, client: QdrantClient, embedder: SparseEmbedder, alias: str) -> None:
        self.client = client
        self.embedder = embedder
        self.alias = alias

    def _target(self) -> str | None:
        targets = {
            entry.alias_name: entry.collection_name
            for entry in self.client.get_aliases().aliases
        }
        return targets.get(self.alias)

    def _name(self, snapshot: str) -> str:
        return f"{self.alias}__sparse_{snapshot}"

    def _base_payload(self, chunk: PolicyChunk, snapshot: str) -> dict:
        return {
            **chunk.model_dump(mode="json"),
            "owner": OWNER,
            "snapshot": snapshot,
            "embedding": self.embedder.spec.model_dump(),
        }

    @staticmethod
    def _payload_without_vector_hash(payload: dict) -> dict:
        return {key: value for key, value in payload.items() if key != "sparse_vector_sha256"}

    def _check_shape(self, collection: str) -> None:
        parameters = self.client.get_collection(collection).config.params
        vectors = parameters.vectors
        sparse_vectors = parameters.sparse_vectors
        if vectors not in (None, {}):
            raise ValueError("Existing collection has an incompatible dense vector schema")
        if (
            not isinstance(sparse_vectors, dict)
            or set(sparse_vectors) != {SPARSE_VECTOR_NAME}
            or sparse_vectors[SPARSE_VECTOR_NAME].modifier != models.Modifier.IDF
        ):
            raise ValueError("Existing collection has an incompatible sparse vector schema")

    @staticmethod
    def _stored_sparse_vector(value: object) -> SparseEmbeddingVector:
        if isinstance(value, models.SparseVector):
            return SparseEmbeddingVector(
                indices=tuple(value.indices), values=tuple(value.values)
            )
        if isinstance(value, dict):
            return SparseEmbeddingVector.model_validate(value)
        raise ValueError("Stored point does not contain a valid sparse vector")

    def _records(self, collection: str) -> dict[str, dict]:
        records: dict[str, dict] = {}
        offset = None
        while True:
            page, offset = self.client.scroll(
                collection_name=collection,
                limit=128,
                offset=offset,
                with_payload=True,
                with_vectors=[SPARSE_VECTOR_NAME],
            )
            for point in page:
                point_id = str(point.id)
                if point_id in records:
                    raise ValueError("Sparse snapshot contains duplicate point IDs")
                if not isinstance(point.vector, dict) or set(point.vector) != {
                    SPARSE_VECTOR_NAME
                }:
                    raise ValueError("Sparse snapshot contains an unexpected vector shape")
                vector = self._stored_sparse_vector(point.vector[SPARSE_VECTOR_NAME])
                payload = point.payload or {}
                if payload.get("sparse_vector_sha256") != sparse_vector_sha256(vector):
                    raise ValueError("Stored sparse vector does not match its integrity hash")
                records[point_id] = payload
            if offset is None:
                return records

    def _verify_snapshot(
        self,
        collection: str,
        chunks: tuple[PolicyChunk, ...],
        snapshot: str,
    ) -> dict[str, dict]:
        """Check exact active IDs, metadata and stored sparse-vector integrity."""
        self._check_shape(collection)
        records = self._records(collection)
        expected = {
            chunk.metadata.chunk_id: self._base_payload(chunk, snapshot)
            for chunk in chunks
        }
        if set(records) != set(expected):
            raise ValueError("Sparse index differs from the active source snapshot")
        for point_id, payload in records.items():
            if (
                set(payload) != set(expected[point_id]) | {"sparse_vector_sha256"}
                or self._payload_without_vector_hash(payload) != expected[point_id]
            ):
                raise ValueError("Sparse index payload differs from the active source snapshot")
        return records

    def synchronize(self, registry_path: Path) -> dict:
        """Reconcile every active passage without touching dense or historical collections."""
        self.embedder.prepare()
        chunks = read_active_chunks(registry_path)
        if not chunks:
            raise ValueError("No active passages to index")
        snapshot = sparse_snapshot_fingerprint(chunks, self.embedder.spec)
        collection = self._name(snapshot)
        physical_names = {
            item.name for item in self.client.get_collections().collections
        }
        if self.alias in physical_names:
            raise ValueError(
                "Configured sparse alias is already a physical collection; choose a new alias"
            )
        previous_target = self._target()
        if previous_target and not previous_target.startswith(f"{self.alias}__sparse_"):
            raise ValueError("Refusing to replace an alias owned by another index")

        expected = {
            chunk.metadata.chunk_id: self._base_payload(chunk, snapshot)
            for chunk in chunks
        }
        records: dict[str, dict] = {}
        if collection in physical_names:
            self._check_shape(collection)
            records = self._records(collection)
            for point_id, payload in records.items():
                if (
                    point_id not in expected
                    or self._payload_without_vector_hash(payload) != expected[point_id]
                ):
                    raise ValueError(
                        "Existing sparse snapshot contains unexpected or modified payloads"
                    )

        missing = [
            chunk for chunk in chunks if chunk.metadata.chunk_id not in records
        ]
        if missing and previous_target == collection:
            raise ValueError(
                "Active sparse snapshot is incomplete; refusing to modify it during searches"
            )
        if missing:
            vectors = self.embedder.encode_passages([chunk.text for chunk in missing])
            validate_sparse_vectors(vectors, len(missing))
            if collection not in physical_names:
                self.client.create_collection(
                    collection_name=collection,
                    vectors_config={},
                    sparse_vectors_config={
                        SPARSE_VECTOR_NAME: models.SparseVectorParams(
                            modifier=models.Modifier.IDF
                        )
                    },
                )
            self.client.upsert(
                collection_name=collection,
                wait=True,
                points=[
                    models.PointStruct(
                        id=chunk.metadata.chunk_id,
                        vector={
                            SPARSE_VECTOR_NAME: models.SparseVector(
                                indices=list(vector.indices),
                                values=list(vector.values),
                            )
                        },
                        payload={
                            **expected[chunk.metadata.chunk_id],
                            "sparse_vector_sha256": sparse_vector_sha256(vector),
                        },
                    )
                    for chunk, vector in zip(missing, vectors, strict=True)
                ],
            )

        self._verify_snapshot(collection, chunks, snapshot)
        if sparse_snapshot_fingerprint(
            read_active_chunks(registry_path), self.embedder.spec
        ) != snapshot:
            raise ValueError("Registry changed during sparse indexing; retry synchronization")

        changed = previous_target != collection
        if changed:
            operations = []
            if previous_target:
                operations.append(
                    models.DeleteAliasOperation(
                        delete_alias=models.DeleteAlias(alias_name=self.alias)
                    )
                )
            operations.append(
                models.CreateAliasOperation(
                    create_alias=models.CreateAlias(
                        collection_name=collection, alias_name=self.alias
                    )
                )
            )
            self.client.update_collection_aliases(change_aliases_operations=operations)
        return {
            "status": "ok",
            "alias": self.alias,
            "collection": collection,
            "snapshot": snapshot,
            "active_chunks": len(chunks),
            "embedded_chunks": len(missing),
            "alias_switched": changed,
            "embedding": self.embedder.spec.model_dump(),
            "scope": "Sparse BM25 only; dense and historical collections retained",
        }

    def search(
        self, registry_path: Path, request: PolicySearchRequest
    ) -> SparsePolicySearchResponse:
        """Reject stale sources and return ranked BM25 evidence with canonical citations."""
        self.embedder.prepare()
        chunks = read_active_chunks(registry_path)
        if not chunks:
            raise ValueError("No active passages to search")
        active = {chunk.metadata.chunk_id: chunk for chunk in chunks}
        snapshot = sparse_snapshot_fingerprint(chunks, self.embedder.spec)
        collection = self._name(snapshot)
        if self._target() != collection:
            raise ValueError(
                "Sparse index is missing or stale; run scripts/index_sparse_policies.py"
            )
        records = self._verify_snapshot(collection, chunks, snapshot)
        query_vector = self.embedder.encode_query(request.query)
        points = self.client.query_points(
            collection_name=collection,
            query=models.SparseVector(
                indices=list(query_vector.indices), values=list(query_vector.values)
            ),
            using=SPARSE_VECTOR_NAME,
            limit=request.k,
            query_filter=policy_metadata_filter(
                category=request.category,
                document_id=request.document_id,
                version=request.version,
            ),
            with_payload=True,
        ).points
        hits = []
        for rank, point in enumerate(points, start=1):
            passage_id = str(point.id)
            chunk = active.get(passage_id)
            if chunk is None or point.payload != records.get(passage_id):
                raise ValueError("Retrieved sparse passage differs from the active snapshot")
            metadata = chunk.metadata
            hits.append(
                SparsePolicyHit(
                    passage_id=passage_id,
                    text=chunk.text,
                    score=point.score,
                    rank=rank,
                    document_id=metadata.document_id,
                    document_name=metadata.document_name,
                    source=metadata.source,
                    version=metadata.version,
                    section_id=metadata.section_id,
                    page_number=metadata.page_number,
                    snapshot=snapshot,
                    citation=citation_for(chunk),
                )
            )
        if (
            self._target() != collection
            or sparse_snapshot_fingerprint(
                read_active_chunks(registry_path), self.embedder.spec
            )
            != snapshot
        ):
            raise ValueError("Active sources changed during sparse retrieval; retry the question")
        self._verify_snapshot(collection, chunks, snapshot)
        return SparsePolicySearchResponse(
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
        )
