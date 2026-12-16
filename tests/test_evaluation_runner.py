"""Human-review gating and mode comparison for the preliminary evaluator."""

import json

import pytest

from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.embeddings.sparse import SparseEmbeddingSpec
from ecommerce_assistant.evaluation.runner import run_retrieval_evaluation
from ecommerce_assistant.ingestion.chunking import ChunkingConfig
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks
from ecommerce_assistant.retrieval.dense import (
    PolicyHit,
    PolicySearchFilters,
    PolicySearchRequest,
    PolicySearchResponse,
    citation_for,
    snapshot_fingerprint,
)
from ecommerce_assistant.retrieval.snapshot import corpus_fingerprint


def _evaluation_data(tmp_path, policy_sources, *, validated):
    root, _ = policy_sources
    manifest_path = root / "manifest.json"
    registry_path = tmp_path / "registry.sqlite3"
    ingest_corpus(
        load_policy_corpus(manifest_path), ChunkingConfig(), registry_path
    )
    chunks = read_active_chunks(registry_path)
    passage = next(chunk for chunk in chunks if chunk.metadata.section_id == "RET-01")
    status = "HUMAN_VALIDATED" if validated else "PENDING_HUMAN_REVIEW"
    source = {
        "document_id": passage.metadata.document_id,
        "version": passage.metadata.version,
    }
    data = tmp_path / "evaluation"
    data.mkdir()
    files = {
        "questions.json": {
            "format_version": 1,
            "dataset_id": "test-evaluation-runner",
            "annotation_status": "PENDING_HUMAN_REVIEW",
            "expected_question_count": 2,
            "questions": [
                {
                    "question_id": "q-001",
                    "text": "What is the return request deadline?",
                    "language": "en",
                    "category": "returns",
                    "question_type": "factual",
                    "split": "development",
                    "intent_group": "return_deadline",
                    "answerability": "answerable",
                    "source_document_versions": [source],
                    "relevant_passage_ids": [passage.metadata.chunk_id],
                    "human_review_status": status,
                },
                {
                    "question_id": "q-002",
                    "text": "What is the status of order DS-1048?",
                    "language": "en",
                    "category": "returns",
                    "question_type": "unanswerable",
                    "split": "development",
                    "intent_group": "order_status",
                    "answerability": "unanswerable",
                    "source_document_versions": [],
                    "relevant_passage_ids": [],
                    "human_review_status": status,
                },
            ],
        },
        "qrels.json": {
            "format_version": 1,
            "dataset_id": "test-evaluation-runner",
            "omitted_pair_relevance": 0,
            "relevance_scale": {
                "0": "non_relevant",
                "1": "partially_relevant",
                "2": "relevant",
                "3": "directly_relevant_and_essential",
            },
            "qrels": [
                {
                    "question_id": "q-001",
                    "passage_id": passage.metadata.chunk_id,
                    "relevance": 3,
                    "document_id": passage.metadata.document_id,
                    "document_version": passage.metadata.version,
                    "section_id": passage.metadata.section_id,
                    "human_review_status": status,
                }
            ],
        },
        "reference_answers.json": {
            "format_version": 1,
            "dataset_id": "test-evaluation-runner",
            "answers": [
                {
                    "question_id": "q-001",
                    "answer": "A return can be requested within the documented window.",
                    "answerability": "answerable",
                    "source_passage_ids": [passage.metadata.chunk_id],
                    "source_document_versions": [source],
                    "human_review_status": status,
                },
                {
                    "question_id": "q-002",
                    "answer": "The corpus contains no order-specific status.",
                    "answerability": "unanswerable",
                    "source_passage_ids": [],
                    "source_document_versions": [],
                    "human_review_status": status,
                },
            ],
        },
    }
    for filename, payload in files.items():
        (data / filename).write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
    return data, manifest_path, registry_path, chunks, passage


def test_runner_compares_three_modes_on_validated_development_only(
    tmp_path, policy_sources
):
    data, manifest, registry, chunks, passage = _evaluation_data(
        tmp_path, policy_sources, validated=True
    )
    embedding = EmbeddingSpec(
        model_id="test",
        revision="test",
        dimension=3,
        max_sequence_length=128,
        encoder_version="test",
        torch_version="test",
        transformers_version="test",
        tokenizers_version="test",
        device="cpu",
    )
    sparse_embedding = SparseEmbeddingSpec(
        mmh3_version="test",
        stemmer_version="test",
        model_artifact_sha256="b" * 64,
    )
    calls = []

    def search(_registry, request: PolicySearchRequest, *, method: str):
        calls.append((request.query, method, request.k))
        snapshot = snapshot_fingerprint(chunks, embedding)
        hit = PolicyHit(
            score=0.5,
            chunk=passage,
            citation=citation_for(passage),
            rank=1,
            dense_rank=1 if method in {"dense", "hybrid"} else None,
            sparse_rank=1 if method in {"sparse", "hybrid"} else None,
            dense_score=0.5 if method in {"dense", "hybrid"} else None,
            sparse_score=2.0 if method in {"sparse", "hybrid"} else None,
            rrf_score=1 / 61 + 1 / 61 if method == "hybrid" else None,
        )
        return PolicySearchResponse(
            query=request.query,
            method=method,
            snapshot=snapshot,
            embedding=embedding,
            hits=(hit,),
            filters=PolicySearchFilters(category=request.category),
            corpus_snapshot=corpus_fingerprint(chunks),
            dense_snapshot=snapshot if method in {"dense", "hybrid"} else None,
            sparse_snapshot="a" * 64 if method in {"sparse", "hybrid"} else None,
            dense_embedding=embedding if method in {"dense", "hybrid"} else None,
            sparse_embedding=sparse_embedding if method in {"sparse", "hybrid"} else None,
            rrf_constant=60 if method == "hybrid" else None,
        )

    report = run_retrieval_evaluation(data, manifest, registry, search)

    assert report.validated_question_ids == ("q-001", "q-002")
    assert report.answerable_questions == 1
    assert report.unanswerable_questions == 1
    assert report.excluded_pending_human_review == 0
    assert report.corpus_snapshot == corpus_fingerprint(chunks)
    assert report.dense_snapshot == snapshot_fingerprint(chunks, embedding)
    assert report.sparse_snapshot == "a" * 64
    assert report.dense_embedding == embedding
    assert report.sparse_embedding == sparse_embedding
    assert [item.method for item in report.methods] == ["dense", "sparse", "hybrid"]
    assert all(item.metrics.queries == 1 for item in report.methods)
    assert all(item.metrics.at_k[-1].k == 10 for item in report.methods)
    assert len(calls) == 3
    assert all(call[0] == "What is the return request deadline?" for call in calls)
    assert all(call[2] == 10 for call in calls)


def test_runner_refuses_to_score_pending_development_annotations(
    tmp_path, policy_sources
):
    data, manifest, registry, _, _ = _evaluation_data(
        tmp_path, policy_sources, validated=False
    )
    called = False

    def search(*_args, **_kwargs):
        nonlocal called
        called = True
        raise AssertionError("Pending annotations must not be evaluated")

    with pytest.raises(ValueError, match="No fully human-validated"):
        run_retrieval_evaluation(data, manifest, registry, search)
    assert not called
