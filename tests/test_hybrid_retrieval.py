"""RRF formulas, coordinated in-memory retrieval and canonical RAG integration."""

import hashlib
import re
from collections import Counter

import pytest
from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.embeddings.sparse import (
    SparseEmbeddingSpec,
    SparseEmbeddingVector,
)
from ecommerce_assistant.ingestion.chunking import ChunkingConfig
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks
from ecommerce_assistant.rag.answers import citation_from_passage_id
from ecommerce_assistant.rag.groq import ProviderResult
from ecommerce_assistant.rag.models import AnswerDraft
from ecommerce_assistant.rag.pipeline import answer_question
from ecommerce_assistant.retrieval.dense import (
    DensePolicyIndex,
    PolicyHit,
    PolicySearchRequest,
    citation_for,
)
from ecommerce_assistant.retrieval.hybrid import (
    HybridRetrievalError,
    HybridSearchConfig,
    PolicyRetrievalService,
    reciprocal_rank_fusion,
)
from ecommerce_assistant.retrieval.snapshot import corpus_fingerprint
from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex


def _token_id(token: str) -> int:
    return int.from_bytes(hashlib.sha256(token.encode("utf-8")).digest()[:4], "big")


def _sparse_vector(text: str, *, query: bool) -> SparseEmbeddingVector:
    counts = Counter(re.findall(r"[a-z0-9]+", text.casefold()))
    items = sorted((_token_id(token), count) for token, count in counts.items())
    return SparseEmbeddingVector(
        indices=tuple(index for index, _ in items),
        values=tuple(1.0 if query else count / (count + 0.5) for _, count in items),
    )


class FakeDenseEmbedder:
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


class FakeSparseEmbedder:
    def __init__(self) -> None:
        self.spec = SparseEmbeddingSpec(
            mmh3_version="test",
            stemmer_version="test",
            model_artifact_sha256="a" * 64,
        )

    def prepare(self) -> None:
        return None

    def encode_passages(self, texts: list[str]) -> list[SparseEmbeddingVector]:
        return [_sparse_vector(text, query=False) for text in texts]

    def encode_query(self, query: str) -> SparseEmbeddingVector:
        return _sparse_vector(query, query=True)


@pytest.fixture
def retrieval_setup(policy_sources, tmp_path):
    root, _ = policy_sources
    registry = tmp_path / "registry.sqlite3"
    ingest_corpus(
        load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry
    )
    chunks = read_active_chunks(registry)
    client = QdrantClient(":memory:")
    dense = DensePolicyIndex(client, FakeDenseEmbedder(), "hybrid_test_dense")
    sparse = SparsePolicyIndex(client, FakeSparseEmbedder(), "hybrid_test_sparse")
    dense.synchronize(registry)
    sparse.synchronize(registry)
    service = PolicyRetrievalService(
        dense,
        sparse,
        HybridSearchConfig(
            dense_candidates=2,
            sparse_candidates=2,
            rrf_constant=60,
        ),
    )
    yield root, registry, chunks, client, dense, sparse, service
    client.close()


def _hit(chunk, *, rank, branch, score):
    return PolicyHit(
        score=score,
        chunk=chunk,
        citation=citation_for(chunk),
        rank=rank,
        dense_rank=rank if branch == "dense" else None,
        sparse_rank=rank if branch == "sparse" else None,
        dense_score=score if branch == "dense" else None,
        sparse_score=score if branch == "sparse" else None,
    )


def test_rrf_rejects_malformed_nonpositive_branch_rank(retrieval_setup):
    chunk = retrieval_setup[2][0]
    malformed = _hit(chunk, rank=1, branch="dense", score=0.5).model_copy(
        update={"dense_rank": 0}
    )
    with pytest.raises(ValueError, match="ranks must start at 1"):
        reciprocal_rank_fusion([malformed], [])


def test_rrf_matches_manual_formula_for_overlap_and_single_branch_results(
    retrieval_setup,
):
    chunks = retrieval_setup[2]
    dense_hits = [_hit(chunks[0], rank=1, branch="dense", score=0.8),
                  _hit(chunks[1], rank=2, branch="dense", score=0.7)]
    sparse_hits = [_hit(chunks[1], rank=1, branch="sparse", score=3.5)]

    fused = reciprocal_rank_fusion(dense_hits, sparse_hits, rrf_constant=60, top_k=2)

    assert fused[0].chunk == chunks[1]
    assert fused[0].rrf_score == pytest.approx(1 / 62 + 1 / 61)
    assert fused[0].dense_rank == 2 and fused[0].sparse_rank == 1
    assert fused[0].dense_score == 0.7 and fused[0].sparse_score == 3.5
    assert fused[1].chunk == chunks[0]
    assert fused[1].rrf_score == pytest.approx(1 / 61)
    assert fused[1].sparse_rank is None


def test_rrf_deduplicates_by_uuid_and_breaks_equal_scores_deterministically(
    retrieval_setup,
):
    first, second = sorted(retrieval_setup[2], key=lambda chunk: chunk.metadata.chunk_id)
    dense_hits = [
        _hit(first, rank=1, branch="dense", score=0.5),
        _hit(first, rank=2, branch="dense", score=0.4),
    ]
    sparse_hits = [_hit(second, rank=1, branch="sparse", score=4.0)]

    fused = reciprocal_rank_fusion(dense_hits, sparse_hits, top_k=10)

    assert [hit.chunk.metadata.chunk_id for hit in fused] == [
        first.metadata.chunk_id,
        second.metadata.chunk_id,
    ]
    assert len({hit.chunk.metadata.chunk_id for hit in fused}) == len(fused)
    assert fused[0].rrf_score == fused[1].rrf_score
    assert fused[0].dense_rank == 1


def test_rrf_empty_rankings_return_no_candidates():
    assert reciprocal_rank_fusion([], []) == ()


@pytest.mark.parametrize(
    ("rrf_constant", "top_k"),
    [(0, 1), (-1, 1), (60, 0), (60, 101), (True, 1)],
)
def test_rrf_rejects_invalid_parameters(rrf_constant, top_k):
    with pytest.raises(ValueError):
        reciprocal_rank_fusion(
            [], [], rrf_constant=rrf_constant, top_k=top_k
        )


@pytest.mark.parametrize(
    "values",
    [
        {"dense_candidates": 0},
        {"sparse_candidates": 101},
        {"rrf_constant": 0},
        {"rrf_constant": True},
    ],
)
def test_hybrid_config_rejects_invalid_parameters(values):
    with pytest.raises(ValueError):
        HybridSearchConfig(**values)


def test_dense_sparse_and_hybrid_modes_share_filters_and_corpus(
    retrieval_setup,
):
    _, registry, chunks, _, _, _, service = retrieval_setup
    request = PolicySearchRequest(
        query="return request",
        category="returns",
        document_id="policy-returns",
        version="1.0.0",
        k=1,
    )
    expected_corpus = corpus_fingerprint(chunks)

    dense = service.search(registry, request, method="dense")
    sparse = service.search(registry, request, method="sparse")
    hybrid = service.search(registry, request, method="hybrid")

    for result, method in ((dense, "dense"), (sparse, "sparse"), (hybrid, "hybrid")):
        assert result.query == request.query
        assert result.method == method
        assert result.filters.category == request.category
        assert result.filters.document_id == request.document_id
        assert result.filters.version == request.version
        assert result.corpus_snapshot == expected_corpus
        assert all(hit.chunk.metadata.category == "returns" for hit in result.hits)
    assert dense.dense_snapshot is not None and dense.sparse_snapshot is None
    assert sparse.dense_snapshot is None and sparse.sparse_snapshot is not None
    assert hybrid.dense_snapshot == dense.snapshot
    assert hybrid.sparse_snapshot == sparse.sparse_snapshot
    assert hybrid.rrf_constant == 60
    assert len(hybrid.hits) == 1
    assert hybrid.hits[0].rank == 1
    assert hybrid.hits[0].rrf_score == hybrid.hits[0].score
    assert hybrid.hits[0].citation == citation_for(hybrid.hits[0].chunk)


def test_incompatible_branch_corpus_returns_structured_error(retrieval_setup, monkeypatch):
    _, registry, _, _, _, sparse, service = retrieval_setup
    original_search = sparse.search

    def mismatched_search(path, request):
        response = original_search(path, request)
        return response.model_copy(update={"corpus_snapshot": "0" * 64})

    monkeypatch.setattr(sparse, "search", mismatched_search)

    with pytest.raises(HybridRetrievalError) as error:
        service.search(registry, PolicySearchRequest(query="return"), method="hybrid")

    assert error.value.code == "corpus_mismatch"
    assert error.value.branch == "sparse"


def test_incompatible_sparse_snapshot_identifier_is_rejected(
    retrieval_setup, monkeypatch
):
    _, registry, _, _, _, sparse, service = retrieval_setup
    original_search = sparse.search

    def mismatched_search(path, request):
        response = original_search(path, request)
        return response.model_copy(update={"snapshot": "0" * 64})

    monkeypatch.setattr(sparse, "search", mismatched_search)

    with pytest.raises(HybridRetrievalError) as error:
        service.search(registry, PolicySearchRequest(query="return"), method="hybrid")

    assert error.value.code == "snapshot_mismatch"


def test_hybrid_passes_identical_filters_to_both_branches(retrieval_setup, monkeypatch):
    _, registry, _, _, dense, sparse, service = retrieval_setup
    dense_requests = []
    sparse_requests = []
    original_dense_search = dense.search
    original_sparse_search = sparse.search

    def capture_dense(path, request):
        dense_requests.append(request)
        return original_dense_search(path, request)

    def capture_sparse(path, request):
        sparse_requests.append(request)
        return original_sparse_search(path, request)

    monkeypatch.setattr(dense, "search", capture_dense)
    monkeypatch.setattr(sparse, "search", capture_sparse)
    request = PolicySearchRequest(
        query="return",
        category="returns",
        document_id="policy-returns",
        version="1.0.0",
        k=1,
    )

    service.search(registry, request, method="hybrid")

    assert len(dense_requests) == len(sparse_requests) == 1
    for branch_request in (dense_requests[0], sparse_requests[0]):
        assert branch_request.query == request.query
        assert branch_request.category == request.category
        assert branch_request.document_id == request.document_id
        assert branch_request.version == request.version
    assert dense_requests[0].k == service.config.dense_candidates
    assert sparse_requests[0].k == service.config.sparse_candidates


def test_empty_hybrid_result_is_valid_when_filters_match_no_passage(retrieval_setup):
    _, registry, _, _, _, _, service = retrieval_setup
    result = service.search(
        registry,
        PolicySearchRequest(query="return", category="returns", version="99.0.0"),
        method="hybrid",
    )
    assert result.hits == ()
    assert result.corpus_snapshot


def test_incompatible_document_version_is_rejected(retrieval_setup, monkeypatch):
    _, registry, _, _, _, sparse, service = retrieval_setup
    original_search = sparse.search

    def mismatched_search(path, request):
        response = original_search(path, request)
        changed = response.hits[0].model_copy(update={"version": "9.0.0"})
        return response.model_copy(update={"hits": (changed, *response.hits[1:])})

    monkeypatch.setattr(sparse, "search", mismatched_search)

    with pytest.raises(HybridRetrievalError) as error:
        service.search(registry, PolicySearchRequest(query="return"), method="hybrid")

    assert error.value.code == "passage_mismatch"


def test_branch_runtime_failure_is_not_converted_to_empty_results(
    retrieval_setup, monkeypatch
):
    _, registry, _, _, _, sparse, service = retrieval_setup

    def failed_search(*_args, **_kwargs):
        raise RuntimeError("sparse model unavailable")

    monkeypatch.setattr(sparse, "search", failed_search)

    with pytest.raises(RuntimeError, match="sparse model unavailable"):
        service.search(registry, PolicySearchRequest(query="return"), method="hybrid")


def test_branch_value_failure_has_explicit_structured_error(
    retrieval_setup, monkeypatch
):
    _, registry, _, _, _, sparse, service = retrieval_setup
    monkeypatch.setattr(
        sparse,
        "search",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(ValueError("stale index")),
    )

    with pytest.raises(HybridRetrievalError) as error:
        service.search(registry, PolicySearchRequest(query="return"), method="hybrid")

    assert error.value.code == "branch_failure"
    assert error.value.branch == "sparse"


def test_hybrid_retrieval_passes_through_existing_canonical_rag_pipeline(
    retrieval_setup,
):
    _, registry, chunks, _, _, _, service = retrieval_setup

    class FixedProvider:
        def generate(self, question, retrieval):
            reference = citation_from_passage_id(
                retrieval.hits[0].chunk.metadata.chunk_id,
                retrieval,
            )
            return ProviderResult(
                AnswerDraft(
                    status="answered",
                    text="The return policy is described in the cited passage.",
                    citations=(reference,),
                )
            )

    answer = answer_question(
        PolicySearchRequest(query="return", category="returns", k=2),
        index=service,
        registry_path=registry,
        settings=Settings(_env_file=None),
        provider=FixedProvider(),
        method="hybrid",
    )

    assert answer.status == "answered"
    assert answer.retrieval_method == "hybrid"
    assert answer.corpus_snapshot == corpus_fingerprint(chunks)
    assert answer.dense_snapshot and answer.sparse_snapshot
    assert answer.rrf_constant == 60
    assert answer.retrieval_trace[0].rrf_score is not None
    assert answer.citations[0].chunk.metadata.chunk_id in answer.retrieved_chunk_ids
    assert answer.citations[0].display_reference.endswith(
        f"[{answer.citations[0].chunk.metadata.chunk_id}]"
    )


@pytest.mark.parametrize("branch", ["dense", "sparse"])
@pytest.mark.parametrize("field", ["query", "filters", "embedding"])
def test_branch_response_cannot_change_query_filters_or_model_contract(
    retrieval_setup, monkeypatch, branch, field
):
    _, registry, _, _, dense, sparse, service = retrieval_setup
    index = dense if branch == "dense" else sparse
    original_search = index.search

    def changed_search(path, request):
        response = original_search(path, request)
        changes = {
            "query": "a different question",
            "filters": response.filters.model_copy(update={"version": "99.0.0"}),
            "embedding": response.embedding.model_copy(update={"model_id": "other-model"}),
        }
        return response.model_copy(update={field: changes[field]})

    monkeypatch.setattr(index, "search", changed_search)
    expected = {
        "query": "branch_result_invalid",
        "filters": "filter_mismatch",
        "embedding": "snapshot_mismatch",
    }
    with pytest.raises(HybridRetrievalError) as error:
        service.search(registry, PolicySearchRequest(query="return"), method="hybrid")
    assert error.value.code == expected[field]
    assert error.value.branch == branch


@pytest.mark.parametrize(
    ("field", "value", "code"),
    [("rank", 9, "branch_result_invalid"), ("snapshot", "0" * 64, "snapshot_mismatch")],
)
def test_sparse_passage_trace_must_match_response(retrieval_setup, monkeypatch, field, value, code):
    _, registry, _, _, _, sparse, service = retrieval_setup
    original_search = sparse.search

    def changed_search(path, request):
        response = original_search(path, request)
        changed = response.hits[0].model_copy(update={field: value})
        return response.model_copy(update={"hits": (changed, *response.hits[1:])})

    monkeypatch.setattr(sparse, "search", changed_search)
    with pytest.raises(HybridRetrievalError) as error:
        service.search(registry, PolicySearchRequest(query="return"), method="hybrid")
    assert error.value.code == code
    assert error.value.branch == "sparse"


@pytest.mark.parametrize("method", ["dense", "sparse"])
def test_single_mode_does_not_call_unused_branch(retrieval_setup, monkeypatch, method):
    _, registry, _, _, dense, sparse, service = retrieval_setup
    unused = sparse if method == "dense" else dense

    def forbidden(*args, **kwargs):
        raise AssertionError("Unused retrieval branch must not run")

    monkeypatch.setattr(unused, "search", forbidden)
    if method == "dense":
        monkeypatch.setattr(sparse.embedder, "prepare", forbidden)
    response = service.search(registry, PolicySearchRequest(query="return"), method=method)
    assert response.method == method
    assert response.hits
