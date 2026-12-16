"""Offline reranking and RAG integration using fake scoring, never model quality."""

from types import SimpleNamespace

import pytest
from test_hybrid_retrieval import retrieval_setup as retrieval_setup

from ecommerce_assistant.config import Settings
from ecommerce_assistant.rag.answers import citation_from_passage_id
from ecommerce_assistant.rag.groq import ProviderResult
from ecommerce_assistant.rag.models import AnswerDraft
from ecommerce_assistant.rag.pipeline import answer_question
from ecommerce_assistant.retrieval.advanced import AdvancedPolicyRetrievalService
from ecommerce_assistant.retrieval.dense import PolicySearchRequest
from ecommerce_assistant.retrieval.reranking import (
    CrossEncoderReranker,
    RerankingConfig,
    RerankingError,
)
from ecommerce_assistant.retrieval.rewriting import QueryRewriter


class FakeCrossEncoder:
    """Later inputs score higher; equal scores can be enabled explicitly."""

    config = SimpleNamespace(num_labels=1)

    def __init__(self, *, tie=False):
        self.tie = tie
        self.calls = []

    def tokenizer(self, questions, passages, **kwargs):
        return {"input_ids": [[1] * (len(q.split()) + len(p.split()) + 3)
                              for q, p in zip(questions, passages, strict=True)]}

    def predict(self, pairs, **kwargs):
        self.calls.append((pairs, kwargs))
        return [0.0 if self.tie else float(i) for i in range(len(pairs))]


def make_reranker(*, model=None, **settings):
    fake = model or FakeCrossEncoder()
    return CrossEncoderReranker(
        Settings(_env_file=None, **settings),
        model_factory=lambda *args, **kwargs: fake,
    ), fake


def test_reranking_preserves_evidence_scores_and_snapshot(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    original = base.search(registry, PolicySearchRequest(query="return", k=2))
    reranker, fake = make_reranker()
    reranked = reranker.rerank(original, question="original question", top_k=1)

    assert len(reranked.hits) == 1
    before = original.hits[-1]
    after = reranked.hits[0]
    assert after.chunk == before.chunk
    assert after.citation == before.citation
    assert after.score == before.score
    assert after.dense_score == before.dense_score
    assert after.sparse_score == before.sparse_score
    assert after.rrf_score == before.rrf_score
    assert after.pre_rerank_rank == before.rank
    assert after.cross_encoder_score == 1.0
    assert after.rank == 1
    assert reranked.dense_snapshot == original.dense_snapshot
    assert reranked.sparse_snapshot == original.sparse_snapshot
    assert all(pair[0] == "original question" for pair in fake.calls[0][0])


def test_lazy_local_model_is_reused_and_batches_are_explicit(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    response = base.search(registry, PolicySearchRequest(query="return", k=2))
    factory_calls = []
    fake = FakeCrossEncoder()

    def factory(*args, **kwargs):
        factory_calls.append((args, kwargs))
        return fake

    reranker = CrossEncoderReranker(Settings(_env_file=None), model_factory=factory)
    assert not factory_calls
    empty = response.model_copy(update={"hits": ()})
    assert reranker.rerank(empty, question="return").hits == ()
    assert not factory_calls
    reranker.rerank(response, question="return")
    reranker.rerank(response, question="return")
    assert len(factory_calls) == 1
    kwargs = factory_calls[0][1]
    assert kwargs["local_files_only"] is True
    assert kwargs["trust_remote_code"] is False
    assert kwargs["device"] == "cpu"
    assert kwargs["revision"] == reranker.spec.revision
    assert fake.calls[0][1]["batch_size"] == 8
    assert fake.calls[0][1]["apply_softmax"] is False


def test_equal_scores_preserve_previous_rank(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    response = base.search(registry, PolicySearchRequest(query="return", k=2))
    reranker, _ = make_reranker(model=FakeCrossEncoder(tie=True))
    result = reranker.rerank(response, question="return")
    assert [hit.chunk for hit in result.hits] == [hit.chunk for hit in response.hits]


@pytest.mark.parametrize("values", [{"candidates": 0}, {"batch_size": True}, {"candidates": 101}])
def test_invalid_reranking_configuration(values):
    with pytest.raises(ValueError):
        RerankingConfig(**values)


def test_invalid_top_k_and_candidate_budget(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    response = base.search(registry, PolicySearchRequest(query="return", k=2))
    reranker, _ = make_reranker(reranker_candidates=1)
    with pytest.raises(ValueError, match="budget"):
        reranker.rerank(response, question="return", top_k=1)
    with pytest.raises(ValueError, match="top_k"):
        reranker.rerank(response, question="return", top_k=0)


def test_unavailable_model_and_inference_failures_are_explicit(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    response = base.search(registry, PolicySearchRequest(query="return", k=2))

    def unavailable(*args, **kwargs):
        raise OSError("private local path")

    reranker = CrossEncoderReranker(Settings(_env_file=None), model_factory=unavailable)
    with pytest.raises(RerankingError, match="^model_unavailable$"):
        reranker.rerank(response, question="return")
    for values in ([float("nan"), 1.0], [1.0]):
        fake = FakeCrossEncoder()
        fake.predict = lambda *args, _values=values, **kwargs: _values
        reranker, _ = make_reranker(model=fake)
        with pytest.raises(RerankingError, match="inference_failed"):
            reranker.rerank(response, question="return")


def test_long_pairs_are_rejected_without_predict(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    response = base.search(registry, PolicySearchRequest(query="return", k=2))
    reranker, fake = make_reranker(reranker_max_tokens=16)
    with pytest.raises(RerankingError, match="token_limit_exceeded"):
        reranker.rerank(response, question="long question " * 20)
    assert not fake.calls


@pytest.mark.parametrize("method", ["dense", "sparse", "hybrid", "hybrid_reranked"])
def test_modes_use_one_rag_pipeline_and_preserve_original_question(retrieval_setup, method):
    _, registry, _, _, _, _, base = retrieval_setup
    settings = Settings(_env_file=None)
    reranker, fake = make_reranker()
    rewriter = QueryRewriter(settings)
    from langchain_core.runnables import RunnableLambda
    rewriter._chain = RunnableLambda(lambda _: {"focus": "return"})
    # Injected chain models a fake authorized provider; no real API is constructed.
    rewriter._chat = object()
    service = AdvancedPolicyRetrievalService(base, reranker, rewriter)

    class Provider:
        def generate(self, question, retrieval):
            assert question == retrieval.query == "What is the return deadline?"
            assert retrieval.rewrite.status == "rewritten"
            return ProviderResult(AnswerDraft(
                status="answered", text="See the canonical policy.",
                citations=(citation_from_passage_id(
                    retrieval.hits[0].chunk.metadata.chunk_id, retrieval
                ),),
            ))

    answer = answer_question(
        PolicySearchRequest(query="What is the return deadline?", k=1),
        index=service, registry_path=registry, settings=settings, provider=Provider(),
        method=method, rewrite=True,
    )
    assert answer.status == "answered"
    assert answer.retrieval_method == method
    assert answer.rewrite.original_query == answer.query
    assert answer.citations[0].chunk.metadata.chunk_id in answer.retrieved_chunk_ids
    if method == "hybrid_reranked":
        assert answer.reranking.candidate_count == 2
        assert answer.retrieval_trace[0].cross_encoder_score is not None
        assert fake.calls[0][0][0][0] == answer.query
    else:
        assert answer.reranking is None
        assert not fake.calls


def test_query_without_rewrite_does_not_invoke_rewriter_chain(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    reranker, _ = make_reranker()
    service = AdvancedPolicyRetrievalService(
        base, reranker, QueryRewriter(Settings(_env_file=None))
    )
    response = service.search(registry, PolicySearchRequest(query="return", k=1))
    assert response.rewrite.status == "disabled"


@pytest.mark.parametrize("rewrite_failure", [False, True])
def test_five_variant_runner_tracks_stage_times_and_fallbacks(
    tmp_path, policy_sources, rewrite_failure
):
    from langchain_core.runnables import RunnableLambda
    from qdrant_client import QdrantClient
    from test_evaluation_runner import _evaluation_data
    from test_hybrid_retrieval import FakeDenseEmbedder, FakeSparseEmbedder

    from ecommerce_assistant.evaluation.runner import (
        R11C_VARIANTS,
        run_indexed_retrieval_evaluation,
    )
    from ecommerce_assistant.retrieval.dense import DensePolicyIndex
    from ecommerce_assistant.retrieval.hybrid import PolicyRetrievalService
    from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex

    data, manifest, registry, _, _ = _evaluation_data(
        tmp_path, policy_sources, validated=True
    )
    client = QdrantClient(":memory:")
    try:
        dense = DensePolicyIndex(client, FakeDenseEmbedder(), "evaluation_dense")
        sparse = SparsePolicyIndex(client, FakeSparseEmbedder(), "evaluation_sparse")
        dense.synchronize(registry)
        sparse.synchronize(registry)
        reranker, fake = make_reranker()
        rewriter = QueryRewriter(Settings(_env_file=None))
        rewriter._chat = object()

        def rewrite(_):
            if rewrite_failure:
                raise RuntimeError("provider unavailable")
            return {"focus": "return"}

        rewriter._chain = RunnableLambda(rewrite)
        service = AdvancedPolicyRetrievalService(
            PolicyRetrievalService(dense, sparse), reranker, rewriter
        )
        report = run_indexed_retrieval_evaluation(data, manifest, registry, service)
        assert tuple(item.method for item in report.methods) == R11C_VARIANTS
        assert report.reranker_spec == reranker.spec
        assert report.reranker_candidates == 20
        assert report.methods[-1].rewrite_fallbacks == int(rewrite_failure)
        assert report.methods[-1].mean_rewriting_ms >= 0
        assert report.methods[-1].mean_reranking_ms >= 0
        assert report.methods[0].mean_reranking_ms is None
        assert report.methods[0].mean_rewriting_ms is None
        assert len(fake.calls) == 2
        assert report.cutoffs == (1, 3, 5, 10)
    finally:
        client.close()


def test_runtime_inference_exception_is_sanitized(retrieval_setup):
    _, registry, _, _, _, _, base = retrieval_setup
    response = base.search(registry, PolicySearchRequest(query="return", k=2))
    reranker, fake = make_reranker()

    def fail(*args, **kwargs):
        raise RuntimeError("private path and credentials")

    fake.predict = fail
    with pytest.raises(RerankingError, match="^inference_failed$"):
        reranker.rerank(response, question="return")
