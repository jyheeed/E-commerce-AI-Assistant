"""Real in-memory Qdrant with deterministic fake embeddings; no model downloads."""

import json
import math
from unittest.mock import Mock

import pytest
from pydantic import ValidationError
from qdrant_client import QdrantClient, models

from ecommerce_assistant.embeddings.dense import EmbeddingSpec, validate_vectors
from ecommerce_assistant.ingestion.chunking import ChunkingConfig
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks
from ecommerce_assistant.retrieval.dense import (
    DensePolicyIndex,
    PolicySearchRequest,
    snapshot_fingerprint,
)


class FakeEmbedder:
    """Small unit vectors for index behavior only; not a language-quality benchmark."""

    def __init__(self):
        self.spec = EmbeddingSpec(model_id="test-encoder", revision="test-revision", dimension=3,
                                  max_sequence_length=1000, encoder_version="test",
                                  torch_version="test", transformers_version="test",
                                  tokenizers_version="test", device="cpu")
        self.calls = 0

    def encode(self, texts):
        self.calls += 1
        vectors = []
        for text in texts:
            values = [float(text.lower().count("return") + 1),
                      float(text.lower().count("refund") + 1), 1.0]
            norm = math.sqrt(sum(value * value for value in values))
            vectors.append([value / norm for value in values])
        return vectors


@pytest.fixture
def dense_setup(policy_sources, tmp_path):
    root, manifest = policy_sources
    registry = tmp_path / "registry.sqlite3"
    ingest_corpus(load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry)
    embedder = FakeEmbedder()
    client = QdrantClient(":memory:")
    index = DensePolicyIndex(client, embedder, "test_policies")
    yield root, manifest, registry, embedder, client, index
    client.close()


def test_snapshot_sync_is_idempotent_and_search_preserves_evidence(dense_setup):
    _, _, registry, embedder, _, index = dense_setup
    first = index.synchronize(registry)
    assert first["active_chunks"] == 2
    assert first["embedded_chunks"] == 2
    assert first["alias_switched"]
    second = index.synchronize(registry)
    assert second["embedded_chunks"] == 0
    assert not second["alias_switched"]
    assert embedder.calls == 1
    result = index.search(registry, PolicySearchRequest(query="return", category="returns", k=1))
    assert len(result.hits) == 1
    hit = result.hits[0]
    assert hit.chunk.metadata.document_id == "policy-returns"
    assert hit.chunk.metadata.section_id == "RET-01"
    assert "RET-01" in hit.citation
    assert "page" not in hit.citation
    assert 0 < hit.score <= 1.000001


@pytest.mark.parametrize("library", ["transformers_version", "tokenizers_version"])
def test_inference_library_change_publishes_new_snapshot_and_retains_old(dense_setup, library):
    _, _, registry, embedder, client, index = dense_setup
    first = index.synchronize(registry)
    embedder.spec = embedder.spec.model_copy(update={library: "test-next"})

    second = index.synchronize(registry)

    assert second["collection"] != first["collection"]
    assert second["embedded_chunks"] == second["active_chunks"]
    assert client.collection_exists(first["collection"])
    assert index._target() == second["collection"]
    result = index.search(registry, PolicySearchRequest(query="return"))
    assert getattr(result.embedding, library) == "test-next"


def test_dense_v1_alias_migrates_without_deleting_its_collection(dense_setup):
    _, _, registry, _, client, index = dense_setup
    legacy_collection = "test_policies__dense_legacy"
    client.create_collection(legacy_collection, vectors_config=models.VectorParams(
        size=3, distance=models.Distance.COSINE
    ))
    client.update_collection_aliases(change_aliases_operations=[
        models.CreateAliasOperation(create_alias=models.CreateAlias(
            collection_name=legacy_collection, alias_name="test_policies"
        ))
    ])
    legacy_id = "00000000-0000-0000-0000-000000000001"
    client.upsert(collection_name=legacy_collection, points=[models.PointStruct(
        id=legacy_id, vector=[1.0, 0.0, 0.0],
        payload={"owner": "ecommerce-assistant/dense-v1"},
    )])

    report = index.synchronize(registry)

    assert report["collection"] != legacy_collection
    assert client.collection_exists(legacy_collection)
    points, _ = client.scroll(legacy_collection, limit=1, with_payload=True)
    assert points[0].id == legacy_id
    assert points[0].payload == {"owner": "ecommerce-assistant/dense-v1"}
    assert index._target() == report["collection"]


def test_missing_index_and_unknown_filters(dense_setup):
    _, _, registry, _, _, index = dense_setup
    with pytest.raises(ValueError, match="missing or stale"):
        index.search(registry, PolicySearchRequest(query="return"))
    index.synchronize(registry)
    result = index.search(registry, PolicySearchRequest(query="return", version="99.0.0"))
    assert result.hits == ()


def test_registry_update_blocks_stale_search_and_switches_to_new_snapshot(dense_setup):
    root, manifest, registry, _, client, index = dense_setup
    old = index.synchronize(registry)
    manifest["documents"][0]["version"] = "1.1.0"
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    ingest_corpus(load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry)
    with pytest.raises(ValueError, match="missing or stale"):
        index.search(registry, PolicySearchRequest(query="return"))
    new = index.synchronize(registry)
    assert new["collection"] != old["collection"]
    assert client.collection_exists(old["collection"])  # Retained, no longer searched.
    result = index.search(registry, PolicySearchRequest(
        query="return", document_id="policy-returns"
    ))
    assert all(hit.chunk.metadata.version == "1.1.0" for hit in result.hits)


def test_embedding_failure_does_not_switch_active_alias(dense_setup):
    root, manifest, registry, embedder, client, index = dense_setup
    old = index.synchronize(registry)
    manifest["documents"][0]["version"] = "1.1.0"
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    ingest_corpus(load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry)
    embedder.encode = Mock(side_effect=RuntimeError("simulated encoder failure"))
    with pytest.raises(RuntimeError, match="encoder failure"):
        index.synchronize(registry)
    aliases = {entry.alias_name: entry.collection_name for entry in client.get_aliases().aliases}
    assert aliases["test_policies"] == old["collection"]


def test_incomplete_unpublished_snapshot_recovers_without_duplicate_points(dense_setup):
    _, _, registry, embedder, client, index = dense_setup
    chunks = read_active_chunks(registry)
    snapshot = snapshot_fingerprint(chunks, embedder.spec)
    collection = index._name(snapshot)
    client.create_collection(collection, vectors_config={
        "dense": models.VectorParams(size=3, distance=models.Distance.COSINE)
    })
    client.upsert(collection, points=[models.PointStruct(
        id=chunks[0].metadata.chunk_id, vector={"dense": embedder.encode([chunks[0].text])[0]},
        payload=index._payload(chunks[0], snapshot),
    )])
    result = index.synchronize(registry)
    assert result["embedded_chunks"] == 1
    assert client.count(collection, exact=True).count == 2


def test_corrupt_payload_is_rejected_in_sync_and_search(dense_setup):
    _, _, registry, _, client, index = dense_setup
    report = index.synchronize(registry)
    chunk = read_active_chunks(registry)[0]
    client.set_payload(report["collection"], payload={"text": "tampered"},
                       points=[chunk.metadata.chunk_id])
    with pytest.raises(ValueError, match="modified payloads"):
        index.synchronize(registry)
    with pytest.raises(ValueError, match="differs from"):
        index.search(registry, PolicySearchRequest(query="return", k=100))


def test_existing_unrelated_alias_is_not_replaced(dense_setup):
    _, _, registry, _, client, index = dense_setup
    client.create_collection("other", vectors_config=models.VectorParams(
        size=3, distance=models.Distance.COSINE
    ))
    client.update_collection_aliases(change_aliases_operations=[models.CreateAliasOperation(
        create_alias=models.CreateAlias(collection_name="other", alias_name="test_policies")
    )])
    with pytest.raises(ValueError, match="owned by another index"):
        index.synchronize(registry)


@pytest.mark.parametrize("damage", ["missing", "extra", "modified"])
def test_search_rejects_damage_outside_filtered_results(dense_setup, damage):
    """A valid returned passage must not hide damage elsewhere in the snapshot."""
    _, _, registry, embedder, client, index = dense_setup
    report = index.synchronize(registry)
    refund = next(chunk for chunk in read_active_chunks(registry)
                  if chunk.metadata.category == "refunds")
    collection = report["collection"]
    if damage == "missing":
        client.delete(collection, points_selector=[refund.metadata.chunk_id], wait=True)
    elif damage == "extra":
        client.upsert(collection, points=[models.PointStruct(
            id="00000000-0000-0000-0000-000000000000", vector={"dense": [0.0, 1.0, 0.0]},
            payload=index._payload(refund, report["snapshot"]),
        )], wait=True)
    else:
        client.set_payload(collection, payload={"text": "modified refund policy"},
                           points=[refund.metadata.chunk_id], wait=True)
    calls_before = embedder.calls
    with pytest.raises(ValueError, match="differs from the active source snapshot"):
        index.search(registry, PolicySearchRequest(query="return", category="returns", k=1))
    assert embedder.calls == calls_before
    assert client.get_aliases().aliases[0].collection_name == collection


def test_snapshot_damage_during_query_prevents_returning_results(dense_setup):
    """Reject a deletion during the query even when the selected result is intact."""
    _, _, registry, _, client, index = dense_setup
    report = index.synchronize(registry)
    refund = next(chunk for chunk in read_active_chunks(registry)
                  if chunk.metadata.category == "refunds")
    original_query = client.query_points

    def query_then_damage(*args, **kwargs):
        result = original_query(*args, **kwargs)
        client.delete(report["collection"], points_selector=[refund.metadata.chunk_id], wait=True)
        return result

    client.query_points = Mock(side_effect=query_then_damage)
    with pytest.raises(ValueError, match="differs from the active source snapshot"):
        index.search(registry, PolicySearchRequest(query="return", category="returns", k=1))


def test_registry_change_during_build_prevents_alias_publication(dense_setup):
    root, manifest, registry, embedder, client, index = dense_setup
    original_encode = embedder.encode

    def concurrent_update(texts):
        vectors = original_encode(texts)
        manifest["documents"][0]["version"] = "1.1.0"
        (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        ingest_corpus(load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry)
        return vectors

    embedder.encode = concurrent_update
    with pytest.raises(ValueError, match="changed during indexing"):
        index.synchronize(registry)
    assert client.get_aliases().aliases == []
    embedder.encode = original_encode
    assert index.synchronize(registry)["alias_switched"]


def test_registry_change_during_query_prevents_returning_stale_evidence(dense_setup):
    root, manifest, registry, embedder, _, index = dense_setup
    index.synchronize(registry)
    original_encode = embedder.encode

    def concurrent_update(texts):
        vectors = original_encode(texts)
        manifest["documents"][0]["version"] = "1.1.0"
        (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        ingest_corpus(load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry)
        return vectors

    embedder.encode = concurrent_update
    with pytest.raises(ValueError, match="changed during retrieval"):
        index.search(registry, PolicySearchRequest(query="return"))


def test_alias_name_cannot_overwrite_an_existing_physical_collection(dense_setup):
    _, _, registry, _, client, index = dense_setup
    client.create_collection("test_policies", vectors_config=models.VectorParams(
        size=3, distance=models.Distance.COSINE
    ))
    with pytest.raises(ValueError, match="already a physical collection"):
        index.synchronize(registry)
    assert client.collection_exists("test_policies")


@pytest.mark.parametrize("vectors,count,dimension", [
    ([], 1, 3), ([[1, 0]], 1, 3), ([[0, 0, 0]], 1, 3), ([[float("nan"), 1, 1]], 1, 3),
])
def test_invalid_embeddings_are_rejected(vectors, count, dimension):
    with pytest.raises(ValueError):
        validate_vectors(vectors, count, dimension)


@pytest.mark.parametrize("arguments", [
    {"query": " "}, {"query": "x", "k": 0}, {"query": "x", "category": "unknown"},
])
def test_invalid_search_request_is_rejected(arguments):
    with pytest.raises(ValidationError):
        PolicySearchRequest(**arguments)
