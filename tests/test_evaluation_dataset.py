"""Offline tests for evaluation annotations and ranking-metric contracts."""

import json
import math

import pytest
from pydantic import ValidationError

from ecommerce_assistant.evaluation.dataset import validate_dataset
from ecommerce_assistant.evaluation.metrics import (
    aggregate_ranking_metrics,
    calculate_ranking_metrics,
)
from ecommerce_assistant.evaluation.review import build_r09_review
from ecommerce_assistant.ingestion.chunking import ChunkingConfig
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks
from scripts.render_r09_review import _has_reviewer_edits

RELEVANCE_SCALE = {
    "0": "non_relevant",
    "1": "partially_relevant",
    "2": "relevant",
    "3": "directly_relevant_and_essential",
}


def _write_dataset(tmp_path, policy_sources):
    source_root, _ = policy_sources
    manifest_path = source_root / "manifest.json"
    registry_path = tmp_path / "registry.sqlite3"
    corpus = load_policy_corpus(manifest_path)
    ingest_corpus(corpus, ChunkingConfig(), registry_path)
    active_chunks = read_active_chunks(registry_path)
    passage = next(chunk for chunk in active_chunks
                   if chunk.metadata.section_id == "RET-01")
    metadata = passage.metadata
    source = {"document_id": metadata.document_id, "version": metadata.version}
    qrel = {
        "question_id": "q-001",
        "passage_id": metadata.chunk_id,
        "relevance": 3,
        "document_id": metadata.document_id,
        "document_version": metadata.version,
        "section_id": metadata.section_id,
        "human_review_status": "PENDING_HUMAN_REVIEW",
    }
    questions = {
        "format_version": 1,
        "dataset_id": "test-evaluation-v1",
        "annotation_status": "PENDING_HUMAN_REVIEW",
        "expected_question_count": 2,
        "questions": [
            {
                "question_id": "q-001",
                "text": "How long is the return request window?",
                "language": "en",
                "category": "returns",
                "question_type": "factual",
                "split": "development",
                "intent_group": "return-window",
                "answerability": "answerable",
                "source_document_versions": [source],
                "relevant_passage_ids": [metadata.chunk_id],
                "human_review_status": "PENDING_HUMAN_REVIEW",
            },
            {
                "question_id": "q-002",
                "text": "What is my order's current status?",
                "language": "en",
                "category": "returns",
                "question_type": "unanswerable",
                "split": "test",
                "intent_group": "order-status",
                "answerability": "unanswerable",
                "source_document_versions": [],
                "relevant_passage_ids": [],
                "human_review_status": "PENDING_HUMAN_REVIEW",
            },
        ],
    }
    qrels = {
        "format_version": 1,
        "dataset_id": "test-evaluation-v1",
        "omitted_pair_relevance": 0,
        "relevance_scale": RELEVANCE_SCALE,
        "qrels": [qrel],
    }
    answers = {
        "format_version": 1,
        "dataset_id": "test-evaluation-v1",
        "answers": [
            {
                "question_id": "q-001",
                "answer": "The return request window is 14 calendar days after delivery.",
                "answerability": "answerable",
                "source_passage_ids": [metadata.chunk_id],
                "source_document_versions": [source],
                "human_review_status": "PENDING_HUMAN_REVIEW",
            },
            {
                "question_id": "q-002",
                "answer": "The corpus contains no order-specific status.",
                "answerability": "unanswerable",
                "source_passage_ids": [],
                "source_document_versions": [],
                "human_review_status": "PENDING_HUMAN_REVIEW",
            },
        ],
    }
    data_dir = tmp_path / "evaluation"
    data_dir.mkdir()
    files = {
        "questions.json": questions,
        "qrels.json": qrels,
        "reference_answers.json": answers,
    }
    for filename, payload in files.items():
        (data_dir / filename).write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
    return data_dir, manifest_path, registry_path, files


def test_dataset_validator_accepts_provenance_checked_draft(tmp_path, policy_sources):
    data_dir, manifest_path, registry_path, _ = _write_dataset(tmp_path, policy_sources)

    report = validate_dataset(data_dir, manifest_path, registry_path)

    assert report.questions == 2
    assert report.qrels == 1
    assert report.unanswerable_questions == 1
    assert report.questions_pending_human_review == 2
    assert report.active_passages_checked == 2
    assert report.by_split == {"development": 1, "test": 1}


def test_review_sheet_includes_exact_passage_text_and_editable_validation_fields(
    tmp_path, policy_sources
):
    data_dir, manifest_path, registry_path, _ = _write_dataset(tmp_path, policy_sources)
    original_files = {
        path.name: path.read_bytes() for path in data_dir.glob("*.json")
    }

    document = build_r09_review(data_dir, manifest_path, registry_path)

    passage = next(
        chunk
        for chunk in read_active_chunks(registry_path)
        if chunk.metadata.section_id == "RET-01"
    )
    assert "PENDING_HUMAN_REVIEW" in document
    assert passage.metadata.chunk_id in document
    assert "Request a return." in document
    assert "directement pertinent et essentiel" in document
    assert "Validation question/réponse — membre A" in document
    assert "Validation du passage/niveau — membre B" in document
    assert "Passages pertinents proposés : aucun." in document
    assert {path.name: path.read_bytes() for path in data_dir.glob("*.json")} == original_files


def test_review_sheet_refuses_incoherent_dataset_references(tmp_path, policy_sources):
    data_dir, manifest_path, registry_path, files = _write_dataset(tmp_path, policy_sources)
    files["qrels.json"]["qrels"][0]["passage_id"] = "00000000-0000-0000-0000-000000000000"
    (data_dir / "qrels.json").write_text(
        json.dumps(files["qrels.json"]), encoding="utf-8"
    )

    with pytest.raises(ValueError, match="inactive or unknown passage"):
        build_r09_review(data_dir, manifest_path, registry_path)


@pytest.mark.parametrize(
    ("text", "has_edits"),
    [
        ("[ ] Acceptée [ ] À corriger — commentaire :", False),
        ("[x] Acceptée [ ] À corriger — commentaire :", True),
        ("[ ] Acceptée [ ] À corriger — commentaire : note", True),
        ("- **Correction éventuelle :** correction proposée", True),
    ],
)
def test_review_overwrite_guard_detects_human_annotations(text, has_edits):
    assert _has_reviewer_edits(text) is has_edits


def test_dataset_validator_rejects_mojibake_in_french_reference_answers(
    tmp_path, policy_sources
):
    data_dir, manifest_path, registry_path, files = _write_dataset(tmp_path, policy_sources)
    files["questions.json"]["questions"][0]["language"] = "fr"
    files["questions.json"]["questions"][0]["text"] = "Quel est le délai de retour ?"
    files["reference_answers.json"]["answers"][0]["answer"] = "L?article doit être intact."
    for filename, payload in files.items():
        (data_dir / filename).write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )

    with pytest.raises(ValueError, match="Suspicious text encoding marker"):
        validate_dataset(data_dir, manifest_path, registry_path)


@pytest.mark.parametrize(
    ("field", "corrupted"),
    [
        ("question", "L?article est-il intact ?"),
        ("answer", "L\ufffdarticle est intact."),
    ],
)
def test_dataset_validator_rejects_replacement_markers(
    tmp_path, policy_sources, field, corrupted
):
    data_dir, manifest_path, registry_path, files = _write_dataset(tmp_path, policy_sources)
    if field == "question":
        files["questions.json"]["questions"][0]["text"] = corrupted
    else:
        files["reference_answers.json"]["answers"][0]["answer"] = corrupted
    for filename, payload in files.items():
        (data_dir / filename).write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )

    with pytest.raises(ValueError, match="Suspicious text encoding marker"):
        validate_dataset(data_dir, manifest_path, registry_path)


@pytest.mark.parametrize(
    ("defect", "error", "message"),
    [
        ("unknown_passage", ValueError, "inactive or unknown passage"),
        ("stale_source", ValueError, "Active passage is stale"),
        ("duplicate_text", ValueError, "Duplicate question text"),
        ("split_leak", ValueError, "leak across splits"),
        ("stale_version", ValueError, "provenance differs"),
        ("missing_answer", ValueError, "missing or contain unknown"),
        ("invalid_grade", ValidationError, None),
        ("question_qrel_mismatch", ValueError, "passage IDs differ from qrels"),
    ],
)
def test_dataset_validator_rejects_invalid_annotations(
    tmp_path, policy_sources, defect, error, message
):
    data_dir, manifest_path, registry_path, files = _write_dataset(tmp_path, policy_sources)
    questions = files["questions.json"]
    qrels = files["qrels.json"]
    answers = files["reference_answers.json"]
    if defect == "unknown_passage":
        unknown_id = "00000000-0000-0000-0000-000000000001"
        qrels["qrels"][0]["passage_id"] = unknown_id
        questions["questions"][0]["relevant_passage_ids"] = [unknown_id]
        answers["answers"][0]["source_passage_ids"] = [unknown_id]
    elif defect == "duplicate_text":
        questions["questions"][1]["text"] = (
            questions["questions"][0]["text"].upper().rstrip("?") + "!!!"
        )
    elif defect == "stale_source":
        source_path = manifest_path.parent / "returns.md"
        source_path.write_text(
            source_path.read_text(encoding="utf-8") + "\nAdditional changed source text.\n",
            encoding="utf-8",
        )
    elif defect == "split_leak":
        questions["questions"][1]["intent_group"] = questions["questions"][0]["intent_group"]
    elif defect == "stale_version":
        qrels["qrels"][0]["document_version"] = "0.9.0"
    elif defect == "missing_answer":
        answers["answers"].pop()
    elif defect == "invalid_grade":
        qrels["qrels"][0]["relevance"] = 4
    elif defect == "question_qrel_mismatch":
        questions["questions"][0]["relevant_passage_ids"] = []

    for filename, payload in files.items():
        (data_dir / filename).write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(error, match=message):
        validate_dataset(data_dir, manifest_path, registry_path)


def test_ranking_metrics_compute_per_query_binary_and_graded_measures():
    result = calculate_ranking_metrics(
        ["p2", "noise", "p1"],
        {"p1": 3, "p2": 1},
        cutoffs=(1, 2, 3),
    )

    assert result.mrr == 1
    assert result.average_precision == pytest.approx(5 / 6)
    assert result.at_k[0].hit == 1
    assert result.at_k[0].precision == 1
    assert result.at_k[0].recall == 0.5
    assert result.at_k[0].f1 == pytest.approx(2 / 3)
    assert result.at_k[0].ndcg == pytest.approx(1 / 7)
    assert result.at_k[2].recall == 1
    assert result.at_k[2].ndcg == pytest.approx(4.5 / (7 + 1 / math.log2(3)))


def test_ranking_metric_aggregation_computes_macro_map():
    first = calculate_ranking_metrics(
        ["p2", "noise", "p1"], {"p1": 3, "p2": 1}, cutoffs=(1, 3)
    )
    second = calculate_ranking_metrics(
        ["noise", "p1", "p2"], {"p1": 3, "p2": 1}, cutoffs=(1, 3)
    )

    result = aggregate_ranking_metrics([first, second])

    assert result.queries == 2
    assert result.mrr == pytest.approx(0.75)
    assert result.mean_average_precision == pytest.approx(17 / 24)
    assert result.at_k[0].hit == pytest.approx(0.5)


@pytest.mark.parametrize(
    ("ranked", "qrels", "message"),
    [
        (["p1"], {}, "at least one relevant passage"),
        (["p1", "p1"], {"p1": 2}, "must be unique"),
        (["p1"], {"p1": 4}, "range 0–3"),
    ],
)
def test_ranking_metrics_reject_undefined_or_invalid_inputs(ranked, qrels, message):
    with pytest.raises(ValueError, match=message):
        calculate_ranking_metrics(ranked, qrels)
