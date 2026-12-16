"""Sparse index unit cases plus Qdrant in-memory snapshot/search coverage."""

import hashlib
import json
import math
import re
from collections import Counter
from unittest.mock import Mock

import pytest
from qdrant_client import QdrantClient, models

from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.embeddings.sparse import (
    SparseEmbeddingSpec,
    SparseEmbeddingVector,
    sparse_vector_sha256,
)
from ecommerce_assistant.ingestion.chunking import ChunkingConfig
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks
from ecommerce_assistant.retrieval import sparse as sparse_retrieval
from ecommerce_assistant.retrieval.dense import (
    DensePolicyIndex,
    PolicySearchRequest,
    citation_for,
)
from ecommerce_assistant.retrieval.sparse import (
    SPARSE_VECTOR_NAME,
    SparsePolicyIndex,
    sparse_snapshot_fingerprint,
)


def _token_id(token: str) -> int:
    return int.from_bytes(hashlib.sha256(token.encode("utf-8")).digest()[:4], "big")


def _vector(text: str, *, query: bool) -> SparseEmbeddingVector:
    counts = Counter(re.findall(r"[a-z0-9]+", text.casefold()))
    items = sorted((_token_id(token), count) for token, count in counts.items())
    return SparseEmbeddingVector(
        indices=tuple(index for index, _ in items),
        values=tuple(1.0 if query else count / (count + 0.5) for _, count in items),
    )


class FakeSparseEmbedder:
    """Deterministic token encoder for index mechanics, not a relevance benchmark."""

    def __init__(self) -> None:
        self.spec = SparseEmbeddingSpec(
            mmh3_version="test",
            stemmer_version="test",
            model_artifact_sha256="a" * 64,
        )
        self.prepare_calls = 0
        self.passage_calls = 0
        self.query_calls = 0

    def prepare(self) -> None:
        self.prepare_calls += 1

    def encode_passages(self, texts: list[str]) -> list[SparseEmbeddingVector]:
        self.passage_calls += 1
        return [_vector(text, query=False) for text in texts]

    def encode_query(self, query: str) -> SparseEmbeddingVector:
        self.query_calls += 1
        return _vector(query, query=True)


class FakeDenseEmbedder:
    """A stable dense vector used only to prove sparse alias isolation."""

    def __init__(self) -> None:
        self.spec = EmbeddingSpec(
            model_id="test-dense",
            revision="test-revision",
            dimension=3,
            max_sequence_length=128,
            encoder_version="test",
            torch_version="test",
            transformers_version="test",
            tokenizers_version="test",
            device="cpu",
        )

    def encode(self, texts: list[str]) -> list[list[float]]:
        return [[1.0, 0.0, 0.0] for _ in texts]


@pytest.fixture
def sparse_setup(policy_sources, tmp_path):
    root, _ = policy_sources
    registry = tmp_path / "registry.sqlite3"
    ingest_corpus(
        load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry
    )
    client = QdrantClient(":memory:")
    embedder = FakeSparseEmbedder()
    index = SparsePolicyIndex(client, embedder, "test_policies_sparse")
    yield root, registry, embedder, client, index
    client.close()


def test_snapshot_sync_is_idempotent_and_search_preserves_citations(sparse_setup):
    _, registry, embedder, client, index = sparse_setup
    first = index.synchronize(registry)
    second = index.synchronize(registry)

    assert first["active_chunks"] == 2
    assert first["embedded_chunks"] == 2
    assert first["alias_switched"] is True
    assert second["embedded_chunks"] == 0
    assert second["alias_switched"] is False
    assert embedder.passage_calls == 1
    assert client.get_collection(first["collection"]).config.params.sparse_vectors[
        SPARSE_VECTOR_NAME
    ].modifier == models.Modifier.IDF

    chunk = next(
        chunk
        for chunk in read_active_chunks(registry)
        if chunk.metadata.category == "returns"
    )
    query = next(re.finditer(r"[a-z0-9]{4,}", chunk.text.casefold())).group()
    result = index.search(
        registry,
        PolicySearchRequest(
            query=query,
            category="returns",
            document_id=chunk.metadata.document_id,
            version=chunk.metadata.version,
            k=1,
        ),
    )

    assert result.method == "sparse_bm25"
    assert result.snapshot == first["snapshot"]
    assert len(result.hits) == 1
    hit = result.hits[0]
    assert hit.passage_id == chunk.metadata.chunk_id
    assert hit.text == chunk.text
    assert hit.rank == 1
    assert hit.document_id == chunk.metadata.document_id
    assert hit.document_name == chunk.metadata.document_name
    assert hit.source == chunk.metadata.source
    assert hit.version == chunk.metadata.version
    assert hit.section_id == chunk.metadata.section_id
    assert hit.page_number == chunk.metadata.page_number
    assert hit.snapshot == result.snapshot
    assert hit.citation == citation_for(chunk)
    assert math.isfinite(hit.score)
    no_match = index.search(
        registry,
        PolicySearchRequest(query=query, category="returns", version="99.0.0", k=10),
    )
    assert no_match.hits == ()


def test_sparse_index_does_not_change_dense_alias_or_collection(sparse_setup):
    _, registry, _, client, sparse_index = sparse_setup
    dense_index = DensePolicyIndex(client, FakeDenseEmbedder(), "test_policies")
    dense_report = dense_index.synchronize(registry)

    sparse_report = sparse_index.synchronize(registry)

    assert dense_index._target() == dense_report["collection"]
    assert client.collection_exists(dense_report["collection"])
    assert client.collection_exists(sparse_report["collection"])
    assert dense_report["collection"] != sparse_report["collection"]
    assert dense_report["active_chunks"] == sparse_report["active_chunks"]
    dense_points, _ = client.scroll(
        dense_report["collection"], limit=10, with_payload=False, with_vectors=False
    )
    sparse_points, _ = client.scroll(
        sparse_report["collection"], limit=10, with_payload=False, with_vectors=False
    )
    active_ids = {chunk.metadata.chunk_id for chunk in read_active_chunks(registry)}
    assert {str(point.id) for point in dense_points} == active_ids
    assert {str(point.id) for point in sparse_points} == active_ids


def test_model_artifact_change_publishes_new_snapshot_and_retains_old(sparse_setup):
    _, registry, embedder, client, index = sparse_setup
    first = index.synchronize(registry)
    embedder.spec = embedder.spec.model_copy(
        update={"model_artifact_sha256": "b" * 64}
    )

    second = index.synchronize(registry)

    assert second["collection"] != first["collection"]
    assert second["embedded_chunks"] == second["active_chunks"]
    assert client.collection_exists(first["collection"])
    assert index._target() == second["collection"]


def test_corpus_change_blocks_stale_search_and_retains_old_snapshot(sparse_setup):
    root, registry, _, client, index = sparse_setup
    old = index.synchronize(registry)
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["documents"][0]["version"] = "1.1.0"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    ingest_corpus(load_policy_corpus(manifest_path), ChunkingConfig(), registry)

    with pytest.raises(ValueError, match="missing or stale"):
        index.search(registry, PolicySearchRequest(query="return"))
    new = index.synchronize(registry)

    assert new["collection"] != old["collection"]
    assert client.collection_exists(old["collection"])
    result = index.search(
        registry,
        PolicySearchRequest(query="request", document_id="policy-returns"),
    )
    assert all(hit.version == "1.1.0" for hit in result.hits)


def test_unpublished_partial_snapshot_is_completed_without_duplicate_points(sparse_setup):
    _, registry, embedder, client, index = sparse_setup
    chunks = read_active_chunks(registry)
    embedder.prepare()
    snapshot = sparse_snapshot_fingerprint(chunks, embedder.spec)
    collection = index._name(snapshot)
    chunk = chunks[0]
    vector = embedder.encode_passages([chunk.text])[0]
    client.create_collection(
        collection_name=collection,
        vectors_config={},
        sparse_vectors_config={
            SPARSE_VECTOR_NAME: models.SparseVectorParams(modifier=models.Modifier.IDF)
        },
    )
    client.upsert(
        collection_name=collection,
        points=[
            models.PointStruct(
                id=chunk.metadata.chunk_id,
                vector={
                    SPARSE_VECTOR_NAME: models.SparseVector(
                        indices=list(vector.indices), values=list(vector.values)
                    )
                },
                payload={
                    **index._base_payload(chunk, snapshot),
                    "sparse_vector_sha256": sparse_vector_sha256(vector),
                },
            )
        ],
        wait=True,
    )

    report = index.synchronize(registry)

    assert report["embedded_chunks"] == 1
    assert client.count(collection, exact=True).count == len(chunks)
    assert index._target() == collection


def test_modified_stored_vector_is_rejected_before_search(sparse_setup):
    _, registry, _, client, index = sparse_setup
    report = index.synchronize(registry)
    points, _ = client.scroll(
        report["collection"], limit=1, with_payload=True, with_vectors=[SPARSE_VECTOR_NAME]
    )
    point = points[0]
    vector = point.vector[SPARSE_VECTOR_NAME]
    altered_values = [value + 1.0 for value in vector.values]
    client.upsert(
        report["collection"],
        points=[
            models.PointStruct(
                id=point.id,
                vector={
                    SPARSE_VECTOR_NAME: models.SparseVector(
                        indices=vector.indices, values=altered_values
                    )
                },
                payload=point.payload,
            )
        ],
        wait=True,
    )

    with pytest.raises(ValueError, match="integrity hash"):
        index.search(registry, PolicySearchRequest(query="return"))


def test_duplicate_active_passage_ids_are_rejected(sparse_setup, monkeypatch):
    _, registry, _, _, index = sparse_setup
    chunk = read_active_chunks(registry)[0]
    monkeypatch.setattr(
        sparse_retrieval, "read_active_chunks", lambda _: (chunk, chunk)
    )

    with pytest.raises(ValueError, match="duplicate passage IDs"):
        index.synchronize(registry)


def test_registry_change_during_build_does_not_switch_sparse_alias(sparse_setup):
    root, registry, embedder, client, index = sparse_setup
    old = index.synchronize(registry)
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["documents"][0]["version"] = "1.1.0"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    ingest_corpus(load_policy_corpus(manifest_path), ChunkingConfig(), registry)
    original_encode = embedder.encode_passages

    def update_registry_during_encode(texts):
        vectors = original_encode(texts)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["documents"][0]["version"] = "1.2.0"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        ingest_corpus(load_policy_corpus(manifest_path), ChunkingConfig(), registry)
        return vectors

    embedder.encode_passages = update_registry_during_encode

    with pytest.raises(ValueError, match="Registry changed during sparse indexing"):
        index.synchronize(registry)

    assert index._target() == old["collection"]
    assert client.collection_exists(old["collection"])


def test_qdrant_connection_errors_are_not_silently_swallowed(sparse_setup):
    _, registry, embedder, _, _ = sparse_setup
    client = Mock()
    client.get_collections.side_effect = RuntimeError("Qdrant connection refused")
    index = SparsePolicyIndex(client, embedder, "unavailable_sparse")

    with pytest.raises(RuntimeError, match="Qdrant connection refused"):
        index.synchronize(registry)


def test_sparse_payload_corruption_is_rejected_even_with_a_metadata_filter(sparse_setup):
    _, registry, _, client, index = sparse_setup
    report = index.synchronize(registry)
    chunk = next(
        chunk
        for chunk in read_active_chunks(registry)
        if chunk.metadata.category == "refunds"
    )
    client.set_payload(
        report["collection"],
        payload={"text": "modified policy text"},
        points=[chunk.metadata.chunk_id],
        wait=True,
    )

    with pytest.raises(ValueError, match="integrity hash|payload differs"):
        index.search(
            registry,
            PolicySearchRequest(query="return", category="returns", k=1),
        )
