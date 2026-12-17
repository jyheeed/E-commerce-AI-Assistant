"""Behavioral tests for reproducible development benchmarking and safe exports."""

import copy
import csv
import json
import math

import pytest
from qdrant_client import QdrantClient
from test_evaluation_runner import _evaluation_data
from test_hybrid_retrieval import FakeDenseEmbedder, FakeSparseEmbedder
from test_query_rewriting import FakeChat
from test_reranking import make_reranker

from ecommerce_assistant.config import Settings
from ecommerce_assistant.evaluation.metrics import calculate_ranking_metrics
from ecommerce_assistant.evaluation.plotting import load_measured_report
from ecommerce_assistant.evaluation.reporting import (
    export_evaluation,
    latency_statistics,
    summary_rows,
)
from ecommerce_assistant.evaluation.runner import (
    R11C_VARIANTS,
    run_indexed_retrieval_evaluation,
    run_retrieval_evaluation,
)
from ecommerce_assistant.retrieval.advanced import AdvancedPolicyRetrievalService
from ecommerce_assistant.retrieval.hybrid import PolicyRetrievalService
from ecommerce_assistant.retrieval.rewriting import QueryRewriter


@pytest.fixture
def benchmark_setup(tmp_path, policy_sources):
    from ecommerce_assistant.retrieval.dense import DensePolicyIndex
    from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex

    data, manifest, registry, _, _ = _evaluation_data(tmp_path, policy_sources, validated=True)
    client = QdrantClient(":memory:")
    dense = DensePolicyIndex(client, FakeDenseEmbedder(), "benchmark_dense")
    sparse = SparsePolicyIndex(client, FakeSparseEmbedder(), "benchmark_sparse")
    dense.synchronize(registry)
    sparse.synchronize(registry)
    reranker, _ = make_reranker()
    service = AdvancedPolicyRetrievalService(
        PolicyRetrievalService(dense, sparse),
        reranker,
        QueryRewriter(Settings(_env_file=None), chat_model=FakeChat({"focus": "return"})),
    )
    yield data, manifest, registry, service
    client.close()


def _run(setup, **options):
    data, manifest, registry, service = setup
    return run_indexed_retrieval_evaluation(
        data, manifest, registry, service, execution_kind="fixture", **options
    )


def test_cutoff_mrr_map_and_short_lists_match_manual_example():
    result = calculate_ranking_metrics(["noise", "p1", "p2"], {"p1": 3, "p2": 1}, cutoffs=(1, 2, 3))
    assert result.at_k[0].mrr == result.at_k[0].average_precision == 0
    assert result.at_k[1].mrr == 0.5
    assert result.at_k[1].average_precision == 0.25
    assert result.at_k[2].average_precision == pytest.approx(7 / 12)
    assert result.at_k[1].ndcg == pytest.approx((7 / math.log2(3)) / (7 + 1 / math.log2(3)))
    short = calculate_ranking_metrics(["p1"], {"p1": 3, "p2": 1}, cutoffs=(3,)).at_k[0]
    assert short.precision == pytest.approx(1 / 3)
    assert short.recall == short.average_precision == 0.5


def test_latency_distribution_and_measured_search_clock(benchmark_setup):
    data, manifest, registry, service = benchmark_setup
    assert latency_statistics([10, 20, 30, 100]) == {"mean": 40, "median": 25, "p95": 100}
    assert latency_statistics([]) == {"mean": None, "median": None, "p95": None}
    with pytest.raises(ValueError):
        latency_statistics([float("nan")])
    ticks = iter([0.0, 0.1])

    def search(path, request, *, method):
        return service.search(path, request, method=method).model_copy(
            update={"retrieval_ms": 40.0}
        )

    report = run_retrieval_evaluation(
        data, manifest, registry, search, variants=("dense",), clock=lambda: next(ticks)
    )
    result = report.methods[0]
    assert result.mean_latency_ms == pytest.approx(100)
    assert result.median_latency_ms == result.p95_latency_ms == pytest.approx(100)
    assert result.mean_retrieval_ms == 40


def test_five_configs_exports_and_reproducibility(benchmark_setup, tmp_path):
    report = _run(benchmark_setup)
    assert tuple(m.method for m in report.methods) == R11C_VARIANTS
    assert report.validation_status == "UNVERIFIED"
    assert report.execution_kind == "fixture"
    assert all(
        q.status == "not_evaluated" for q in report.queries if q.answerability == "unanswerable"
    )
    assert all(m.metrics.queries == 1 for m in report.methods)
    assert report.run_metadata["parameters"]["planned_context_k"] == 5
    assert report.run_metadata["parameters"]["reranker_candidates"] == 20
    assert report.run_metadata["annotation_sha256"]
    assert report.run_metadata["workspace_source_sha256"]
    assert report.run_metadata["manifest_sha256"]
    output = tmp_path / "first_run"
    export_evaluation(report, output)
    assert {p.name for p in output.iterdir()} == {
        "per_query_results.csv",
        "retrieval_summary.csv",
        "retrieval_results.json",
        "run_metadata.json",
        "retrieval_errors.csv",
    }
    metadata = json.loads((output / "run_metadata.json").read_text(encoding="utf-8"))
    assert metadata["execution_kind"] == "fixture"
    assert metadata["validation_status"] == "UNVERIFIED"
    with (output / "per_query_results.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 40  # two questions x five variants x four cutoffs
    assert all(r["recall"] == "" for r in rows if r["answerability"] == "unanswerable")
    assert all(r["requested_depth"] == "10" for r in rows)
    restored = type(report).model_validate_json(
        (output / "retrieval_results.json").read_text(encoding="utf-8")
    )
    assert restored == report
    repeated = tmp_path / "second_export"
    export_evaluation(report, repeated)
    assert (
        json.loads((repeated / "run_metadata.json").read_text(encoding="utf-8"))[
            "configuration_sha256"
        ]
        == metadata["configuration_sha256"]
    )
    with pytest.raises(FileExistsError):
        export_evaluation(report, output)
    with pytest.raises(ValueError, match="never fixtures"):
        load_measured_report(output)


@pytest.mark.parametrize("defect", ["failure", "empty", "duplicate"])
def test_failures_are_separate_from_valid_empty_rankings(benchmark_setup, tmp_path, defect):
    data, manifest, registry, service = benchmark_setup

    def search(path, request, *, method):
        if method == "sparse" and defect == "failure":
            raise RuntimeError("private API credential must not be exported")
        response = service.search(path, request, method=method)
        if method == "sparse":
            hits = () if defect == "empty" else (response.hits[0], response.hits[0])
            return response.model_copy(update={"hits": hits})
        return response

    report = run_retrieval_evaluation(data, manifest, registry, search)
    sparse = next(m for m in report.methods if m.method == "sparse")
    if defect == "empty":
        assert sparse.errors == 0
        assert sparse.metrics.at_k[0].recall == 0
    else:
        assert sparse.errors == 1
        assert sparse.metrics is None
        assert sparse.successful_answerable_queries == 0
    output = tmp_path / "observations"
    export_evaluation(report, output)
    raw = (output / "retrieval_results.json").read_text(encoding="utf-8")
    assert "private API" not in raw
    with (output / "retrieval_errors.csv").open(encoding="utf-8", newline="") as stream:
        errors = list(csv.DictReader(stream))
    assert len(errors) == int(defect != "empty")


def test_test_split_is_never_retrieved(benchmark_setup):
    data, manifest, registry, service = benchmark_setup
    questions_path = data / "questions.json"
    questions = json.loads(questions_path.read_text(encoding="utf-8"))
    held_out = copy.deepcopy(questions["questions"][0])
    held_out.update(
        {
            "question_id": "q-003",
            "split": "test",
            "intent_group": "held_out_unique",
            "text": "Held-out: how are returns requested?",
        }
    )
    questions["questions"].append(held_out)
    questions["expected_question_count"] = 3
    questions_path.write_text(json.dumps(questions), encoding="utf-8")
    for filename, key in (("qrels.json", "qrels"), ("reference_answers.json", "answers")):
        path = data / filename
        payload = json.loads(path.read_text(encoding="utf-8"))
        held_out_record = copy.deepcopy(payload[key][0])
        held_out_record["question_id"] = "q-003"
        payload[key].append(held_out_record)
        path.write_text(json.dumps(payload), encoding="utf-8")
    calls = []

    def search(path, request, **kwargs):
        calls.append((request.query, request.category, request.k))
        return service.search(path, request, **kwargs)

    report = run_retrieval_evaluation(
        data, manifest, registry, search, variants=R11C_VARIANTS, reranker_candidates=20
    )
    assert {q.question_id for q in report.queries} == {"q-001", "q-002"}
    assert len(calls) == 5
    assert all(
        query != held_out["text"] and category == "returns" and k == 10
        for query, category, k in calls
    )


@pytest.mark.parametrize("answer_state", ["insufficient_context", "error"])
def test_unanswerable_cases_have_separate_abstention_status(benchmark_setup, answer_state):
    report = _run(benchmark_setup, abstention_evaluator=lambda question, response: answer_state)
    unanswerable = [q for q in report.queries if q.answerability == "unanswerable"]
    assert len(unanswerable) == 5
    assert all(q.metrics is None for q in unanswerable)
    if answer_state == "insufficient_context":
        assert all(q.abstention_status == "abstained" for q in unanswerable)
        assert all(m.errors == 0 for m in report.methods)
    else:
        assert all(q.error_code == "abstention_failure" for q in unanswerable)
        assert all(m.errors == 1 for m in report.methods)
    assert all(m.metrics.queries == 1 for m in report.methods)


def test_lower_rerank_budget_excludes_unsupported_cutoff_and_tracks_context(benchmark_setup):
    _, _, _, service = benchmark_setup
    service.reranker.config = service.reranker.config.model_copy(update={"candidates": 5})
    report = _run(benchmark_setup, planned_context_k=3)
    for query in report.queries:
        if query.method.startswith("hybrid_reranked"):
            assert query.cutoffs == (1, 3, 5)
            assert query.requested_k == 5
        else:
            assert query.cutoffs == (1, 3, 5, 10)
        assert len(query.planned_context_ids) <= 3
    assert not any(
        row["method"].startswith("hybrid_reranked") and row["k"] == 10
        for row in summary_rows(report)
    )


def test_partial_review_cannot_be_exported_as_fully_measured(benchmark_setup):
    data, manifest, registry, service = benchmark_setup
    path = data / "reference_answers.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["answers"][0]["human_review_status"] = "PENDING_HUMAN_REVIEW"
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="All development"):
        _run(benchmark_setup, require_all_validated=True)
    report = run_retrieval_evaluation(
        data, manifest, registry, service.search, execution_kind="real"
    )
    assert report.excluded_pending_human_review == 1
    assert report.validation_status == "UNVERIFIED"


def test_language_category_and_question_type_groups_preserve_utf8(benchmark_setup, tmp_path):
    data, _, _, _ = benchmark_setup
    questions_path = data / "questions.json"
    payload = json.loads(questions_path.read_text(encoding="utf-8"))
    french = copy.deepcopy(payload["questions"][0])
    french.update(
        {
            "question_id": "q-003",
            "language": "fr",
            "question_type": "paraphrased",
            "intent_group": "french_return_window",
            "text": "Quel est le délai de retour ?",
        }
    )
    payload["questions"].append(french)
    payload["expected_question_count"] = 3
    questions_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    for filename, key in (("qrels.json", "qrels"), ("reference_answers.json", "answers")):
        path = data / filename
        document = json.loads(path.read_text(encoding="utf-8"))
        entry = copy.deepcopy(document[key][0])
        entry["question_id"] = "q-003"
        if key == "answers":
            entry["answer"] = "Le délai est celui de la politique de retour."
        document[key].append(entry)
        path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    report = _run(benchmark_setup)
    rows = summary_rows(report)
    french_rows = [r for r in rows if r["dimension"] == "language" and r["group"] == "fr"]
    assert len(french_rows) == 20
    assert all(r["successful_queries"] == 1 for r in french_rows)
    assert any(r["dimension"] == "question_type" and r["group"] == "paraphrased" for r in rows)
    export_evaluation(report, tmp_path / "utf8")
    with (tmp_path / "utf8/per_query_results.csv").open(encoding="utf-8", newline="") as stream:
        assert any(row["question"] == french["text"] for row in csv.DictReader(stream))


def test_cli_blocks_pending_annotations_before_client_or_exports(
    tmp_path, policy_sources, monkeypatch
):
    from unittest.mock import Mock

    from scripts import evaluate_retrieval

    data, manifest, registry, _, _ = _evaluation_data(tmp_path, policy_sources, validated=False)
    client = Mock(side_effect=AssertionError("No client before review"))
    monkeypatch.setattr("ecommerce_assistant.services.qdrant_client", client)
    monkeypatch.setattr(
        "sys.argv",
        [
            "evaluate_retrieval.py",
            "--data-dir",
            str(data),
            "--manifest",
            str(manifest),
            "--registry",
            str(registry),
            "--output",
            str(tmp_path / "forbidden"),
            "--include-r11c",
            "--allow-rewrite-api",
        ],
    )
    with pytest.raises(SystemExit) as error:
        evaluate_retrieval.main()
    assert error.value.code == 2
    client.assert_not_called()
    assert not (tmp_path / "forbidden").exists()
