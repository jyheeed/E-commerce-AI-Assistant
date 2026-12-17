"""Generation/agent metrics, human-review guards and final-test configuration contracts."""

import csv
import json

import pytest
from test_evaluation_runner import _evaluation_data

from ecommerce_assistant.agents.models import AgentAnswer
from ecommerce_assistant.evaluation.agent import agent_metrics
from ecommerce_assistant.evaluation.generation import (
    GeneratedSample,
    JudgeDraft,
    judge_agreement,
    lexical_metrics,
    score_generation,
)
from ecommerce_assistant.evaluation.runner import run_retrieval_evaluation
from scripts.review_annotations import apply_reviews, export_review


def test_generation_lexical_and_statement_judge_are_distinct():
    lexical = lexical_metrics("The refund is approved.", "refund approved")
    assert lexical["exact_match"] == 0
    assert lexical["token_f1"] == pytest.approx(0.8)
    sample = GeneratedSample(
        answer="Refund approved",
        status="answered",
        contexts=("Refund approved",),
        passage_ids=("p1",),
        citation_quotes=("Refund approved",),
        canonical_citations_valid=True,
    )

    def judge(_):
        return JudgeDraft(
            statements=["Refund approved", "No fee"],
            supported_statements=[True, False],
            answer_relevant=True,
            correctness=0.5,
            relevant_contexts=[True],
            reference_facts_supported=[True, False],
            supported_citations=[False],
        )

    scores = score_generation(
        "refund?", "Refund approved", sample, relevance={"p1": 3, "p2": 1}, judge=judge
    )
    assert scores["exact_match"] == 1
    assert scores["faithfulness"] == 0.5
    assert scores["citation_validity"] == 1
    assert scores["citation_support"] == 0
    assert scores["context_recall"] == 0.5
    assert score_generation("q", "a", sample)["faithfulness"] is None
    assert judge_agreement([True, False], [True, True])["agreement"] == 0.5


def test_agent_metrics_reject_pending_and_keep_technical_errors():
    answer = AgentAnswer(
        question="outside",
        route="OUT_OF_SCOPE",
        status="clarification",
        text="Clarify",
        mode="offline_extractive",
    )
    record = {
        "expected_route": "OUT_OF_SCOPE",
        "expected_abstention": True,
        "human_review_status": "PENDING_HUMAN_REVIEW",
        "answer": answer.model_dump(),
    }
    with pytest.raises(ValueError, match="reviewed"):
        agent_metrics([record])
    record["human_review_status"] = "HUMAN_VALIDATED"
    metrics = agent_metrics([record])
    assert metrics["routing_accuracy"] == metrics["abstention_recall"] == 1
    assert metrics["sql_execution_accuracy"] is None


def test_two_human_reviews_and_snapshot_are_required(tmp_path, policy_sources):
    data, _, _, _, _ = _evaluation_data(tmp_path, policy_sources, validated=False)
    first, second = tmp_path / "first.csv", tmp_path / "second.csv"
    export_review(data, first)
    export_review(data, second)
    with pytest.raises(ValueError, match="matching approvals"):
        apply_reviews(data, first, second)
    for path, reviewer in ((first, "Reviewer A"), (second, "Reviewer B")):
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            fields = reader.fieldnames
            rows = list(reader)
        for row in rows:
            row.update(decision="APPROVED", reviewer=reviewer)
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    assert apply_reviews(data, first, second) == 2
    assert all(
        q["human_review_status"] == "HUMAN_VALIDATED"
        for q in json.loads((data / "questions.json").read_text(encoding="utf-8"))["questions"]
    )


def test_final_test_requires_a_frozen_development_config(tmp_path):
    with pytest.raises(ValueError, match="frozen"):
        run_retrieval_evaluation(
            tmp_path,
            tmp_path / "manifest",
            tmp_path / "registry",
            lambda *a, **k: None,
            split="test",
        )


def test_statement_agreement_requires_complete_named_human_labels(tmp_path):
    from scripts.evaluate_judge_agreement import evaluate_review

    path = tmp_path / "statement_review.csv"
    fields = [
        "question_id",
        "method",
        "statement_index",
        "statement",
        "automatic_supported",
        "human_supported",
        "reviewer",
    ]
    row = dict(zip(fields, ["q1", "dense", "0", "A factual claim", "true", "", "A"], strict=True))
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerow(row)
    with pytest.raises(ValueError, match="Complete every"):
        evaluate_review(path)
    row["human_supported"] = "false"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerow(row)
    measured = evaluate_review(path)
    assert measured["agreement"] == 0
    assert measured["judgments"] == 1
