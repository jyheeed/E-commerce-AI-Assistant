"""UTF-8 exports, grouped summaries and reproducibility metadata for retrieval runs."""

import csv
import hashlib
import json
import math
import platform
import statistics
import subprocess
from collections.abc import Sequence
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from ecommerce_assistant.evaluation.results import RetrievalEvaluationReport
from ecommerce_assistant.ingestion.chunking import PolicyChunk


def latency_statistics(values: Sequence[float]) -> dict[str, float | None]:
    """Mean, ordinary median and nearest-rank p95; empty populations stay undefined."""
    if not values:
        return {"mean": None, "median": None, "p95": None}
    if any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("Latencies must be finite and nonnegative")
    ordered = sorted(values)
    return {
        "mean": statistics.mean(ordered),
        "median": statistics.median(ordered),
        "p95": ordered[math.ceil(0.95 * len(ordered)) - 1],
    }


def annotation_hashes(data_dir: Path) -> dict[str, str]:
    """Hash exact annotation bytes, including review states."""
    return {
        name: hashlib.sha256((data_dir / name).read_bytes()).hexdigest()
        for name in ("questions.json", "qrels.json", "reference_answers.json")
    }


def collect_run_metadata(
    data_dir: Path,
    manifest_path: Path,
    chunks: tuple[PolicyChunk, ...],
) -> dict:
    """Read Git/code/data versions without credentials, APIs or model loading."""
    root = Path(__file__).resolve().parents[3]

    def git(*args: str) -> str | None:
        try:
            result = subprocess.run(
                ["git", "-C", str(root), *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
                check=False,
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except (OSError, subprocess.TimeoutExpired):
            return None

    status = git("status", "--porcelain", "--untracked-files=all")
    packages = {}
    for name in (
        "pydantic",
        "qdrant-client",
        "sentence-transformers",
        "torch",
        "transformers",
        "tokenizers",
        "fastembed",
        "langchain-core",
        "langchain-groq",
        "groq",
        "mcp",
        "langgraph",
        "sqlglot",
        "streamlit",
    ):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    sources = list((root / "src/ecommerce_assistant").rglob("*.py")) + [
        root / "scripts/evaluate_retrieval.py",
        root / "scripts/evaluate_generation.py",
        root / "scripts/evaluate_agent.py",
        root / "scripts/plot_retrieval_results.py",
    ]
    return {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "git_commit": git("rev-parse", "HEAD"),
        "workspace_dirty": bool(status) if status is not None else None,
        "git_status": status.splitlines() if status else [],
        "workspace_source_sha256": {
            p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(sources)
            if p.is_file()
        },
        "annotation_sha256": annotation_hashes(data_dir),
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "corpus_documents": [
            {"document_id": doc, "version": ver, "source_hash": digest}
            for doc, ver, digest in sorted(
                {(c.metadata.document_id, c.metadata.version, c.metadata.file_hash) for c in chunks}
            )
        ],
        "active_passages": len(chunks),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": packages,
        "percentile_convention": "nearest_rank",
        "metric_convention": "macro_successful_answerable; AP@K denominator=all_positive_qrels",
        "test_split_policy": "excluded_from_search_and_parameter_selection",
    }


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def summary_rows(report: RetrievalEvaluationReport) -> list[dict]:
    """Group successful ranking metrics with explicit population/error/abstention counts."""
    rows = []
    for method in report.methods:
        records = [q for q in report.queries if q.method == method.method]
        groups = [("overall", "all", records)]
        for dimension in ("language", "category", "question_type"):
            groups.extend(
                (dimension, value, [q for q in records if getattr(q, dimension) == value])
                for value in sorted({getattr(q, dimension) for q in records})
            )
        for dimension, value, members in groups:
            for k in report.cutoffs:
                eligible = [q for q in members if k in q.cutoffs]
                if not eligible:
                    continue
                metrics = [
                    item
                    for q in eligible
                    if q.metrics is not None
                    for item in q.metrics.at_k
                    if item.k == k
                ]
                latencies = [q.latency_ms for q in eligible if q.latency_ms is not None]
                stats = latency_statistics(latencies)
                attempts = sum(q.status != "not_evaluated" for q in eligible)
                errors = sum(q.status == "error" for q in eligible)
                abstention_evaluated = sum(
                    q.abstention_status in {"abstained", "answered"} for q in eligible
                )
                row = {
                    "method": method.method,
                    "k": k,
                    "dimension": dimension,
                    "group": value,
                    "answerable_queries": sum(q.answerability == "answerable" for q in eligible),
                    "successful_queries": len(metrics),
                    "attempts": attempts,
                    "errors": errors,
                    "error_rate": errors / attempts if attempts else None,
                    "unanswerable_queries": sum(
                        q.answerability == "unanswerable" for q in eligible
                    ),
                    "not_evaluated": sum(q.status == "not_evaluated" for q in eligible),
                    "abstention_evaluated": abstention_evaluated,
                    "abstentions": sum(q.abstention_status == "abstained" for q in eligible),
                    "rewrite_fallbacks": sum(q.rewrite_status == "fallback" for q in eligible),
                    "mean_latency_ms": stats["mean"],
                    "median_latency_ms": stats["median"],
                    "p95_latency_ms": stats["p95"],
                    "latency_queries": len(latencies),
                    "requested_depth": max(q.requested_k for q in eligible),
                    "planned_context_k": eligible[0].planned_context_k,
                }
                for field in ("hit", "precision", "recall", "f1", "mrr", "ndcg"):
                    row[field] = _mean([getattr(m, field) for m in metrics])
                row["map"] = _mean([m.average_precision for m in metrics])
                for stage in ("retrieval_ms", "reranking_ms", "rewriting_ms"):
                    values = [getattr(q, stage) for q in eligible if getattr(q, stage) is not None]
                    row["mean_" + stage] = _mean(values)
                    row[stage + "_observations"] = len(values)
                rows.append(row)
    return rows


def per_query_rows(report: RetrievalEvaluationReport) -> list[dict]:
    """Emit one row per question/variant/K; missing metrics remain blank, never zero."""
    rows = []
    for q in report.queries:
        for k in q.cutoffs:
            metric = next((m for m in q.metrics.at_k if m.k == k), None) if q.metrics else None
            response = q.retrieval
            row = {
                "question_id": q.question_id,
                "question": q.question,
                "method": q.method,
                "k": k,
                "language": q.language,
                "category": q.category,
                "question_type": q.question_type,
                "answerability": q.answerability,
                "status": q.status,
                "requested_depth": q.requested_k,
                "returned_count": len(response.hits) if response else None,
                "reranking_candidates": response.reranking.candidate_count
                if response and response.reranking
                else None,
                "planned_context_k": q.planned_context_k,
                "planned_context_ids": json.dumps(q.planned_context_ids),
                "latency_ms": q.latency_ms,
                "retrieval_ms": q.retrieval_ms,
                "reranking_ms": q.reranking_ms,
                "rewriting_ms": q.rewriting_ms,
                "rewrite_status": q.rewrite_status,
                "effective_query": response.rewrite.rewritten_query
                if response and response.rewrite
                else q.question,
                "abstention_status": q.abstention_status,
                "error_code": q.error_code,
                "exception_type": q.exception_type,
                "corpus_snapshot": response.corpus_snapshot if response else None,
                "dense_snapshot": response.dense_snapshot if response else None,
                "sparse_snapshot": response.sparse_snapshot if response else None,
            }
            for field in ("hit", "precision", "recall", "f1", "mrr", "ndcg"):
                row[field] = getattr(metric, field) if metric else None
            row["map"] = metric.average_precision if metric else None
            rows.append(row)
    return rows


def _write_csv(path: Path, rows: list[dict], empty_fields: Sequence[str]) -> None:
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]) if rows else empty_fields)
        writer.writeheader()
        writer.writerows(rows)


def export_evaluation(report: RetrievalEvaluationReport, output_dir: Path) -> None:
    """Create a fresh export directory; never overwrite local runs or review artifacts."""
    if not report.queries:
        raise ValueError("Per-query observations are required for exporting a run")
    output_dir.mkdir(parents=True, exist_ok=False)
    per_query = per_query_rows(report)
    _write_csv(output_dir / "per_query_results.csv", per_query, ("question_id", "method", "k"))
    _write_csv(output_dir / "retrieval_summary.csv", summary_rows(report), ("method", "k"))
    errors = [
        {
            "question_id": q.question_id,
            "method": q.method,
            "error_code": q.error_code,
            "exception_type": q.exception_type,
            "latency_ms": q.latency_ms,
        }
        for q in report.queries
        if q.status == "error"
    ]
    _write_csv(
        output_dir / "retrieval_errors.csv",
        errors,
        ("question_id", "method", "error_code", "exception_type", "latency_ms"),
    )
    with (output_dir / "retrieval_results.json").open("x", encoding="utf-8") as stream:
        stream.write(report.model_dump_json(indent=2))
    metadata = {
        **report.run_metadata,
        "dataset_id": report.dataset_id,
        "split": report.split,
        "execution_kind": report.execution_kind,
        "validation_status": report.validation_status,
        "corpus_snapshot": report.corpus_snapshot,
        "dense_snapshot": report.dense_snapshot,
        "sparse_snapshot": report.sparse_snapshot,
        "dense_embedding": report.dense_embedding.model_dump() if report.dense_embedding else None,
        "sparse_embedding": report.sparse_embedding.model_dump()
        if report.sparse_embedding
        else None,
        "reranker_spec": report.reranker_spec.model_dump() if report.reranker_spec else None,
        "rewrite_model": report.rewrite_model,
        "validated_question_ids": report.validated_question_ids,
        "excluded_pending_human_review": report.excluded_pending_human_review,
        "export_status": "complete",
    }
    metadata["configuration_sha256"] = hashlib.sha256(
        json.dumps(metadata.get("parameters", {}), sort_keys=True).encode("utf-8")
    ).hexdigest()
    # Write the completion metadata last; incomplete directories are never valid plot inputs.
    with (output_dir / "run_metadata.json").open("x", encoding="utf-8") as stream:
        json.dump(metadata, stream, ensure_ascii=False, indent=2)
