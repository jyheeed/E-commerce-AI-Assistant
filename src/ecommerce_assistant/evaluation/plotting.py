"""Generate scientific figures only from complete, measured development exports."""

import json
from pathlib import Path

from ecommerce_assistant.evaluation.reporting import summary_rows
from ecommerce_assistant.evaluation.results import RetrievalEvaluationReport


def load_measured_report(input_dir: Path) -> RetrievalEvaluationReport:
    """Refuse fixture, partial and failed runs before importing any plotting backend."""
    metadata = json.loads((input_dir / "run_metadata.json").read_text(encoding="utf-8"))
    report = RetrievalEvaluationReport.model_validate_json(
        (input_dir / "retrieval_results.json").read_text(encoding="utf-8")
    )
    if (
        metadata.get("export_status") != "complete"
        or metadata.get("execution_kind") != "real"
        or metadata.get("validation_status") not in {"MEASURED_DEVELOPMENT", "MEASURED_TEST"}
        or report.execution_kind != "real"
        or report.validation_status not in {"MEASURED_DEVELOPMENT", "MEASURED_TEST"}
        or any(q.status == "error" for q in report.queries)
    ):
        raise ValueError("Performance plots require a complete measured real run, never fixtures")
    return report


def plot_retrieval_results(input_dir: Path, output_dir: Path) -> tuple[Path, ...]:
    """Write Recall/nDCG/MRR curves, latency distributions and FR/EN comparison."""
    report = load_measured_report(input_dir)
    rows = summary_rows(report)
    overall = [r for r in rows if r["dimension"] == "overall" and r["successful_queries"]]
    if not overall:
        raise ValueError("No successful answerable measurements to plot")
    # Optional dependency is isolated from package import and offline ranking tests.
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_dir.mkdir(parents=True, exist_ok=False)
    outputs = []
    methods = [method.method for method in report.methods]
    for metric, title in (("recall", "Recall@K"), ("ndcg", "nDCG@K"), ("mrr", "MRR@K")):
        fig, ax = plt.subplots(figsize=(8, 5))
        for method in methods:
            points = sorted([r for r in overall if r["method"] == method], key=lambda r: r["k"])
            if points:
                ax.plot(
                    [r["k"] for r in points], [r[metric] for r in points], marker="o", label=method
                )
        ax.set(xlabel="K", ylabel=title, title="Development — " + title, ylim=(0, 1.05))
        ax.legend(fontsize=8)
        ax.grid(alpha=0.25)
        fig.tight_layout()
        path = output_dir / (metric + "_at_k.png")
        fig.savefig(path, dpi=180)
        plt.close(fig)
        outputs.append(path)
    fig, ax = plt.subplots(figsize=(10, 5))
    for offset, (field, label) in enumerate(
        (
            ("mean_latency_ms", "Mean"),
            ("median_latency_ms", "Median"),
            ("p95_latency_ms", "p95 (nearest rank)"),
        )
    ):
        values = [getattr(method, field) for method in report.methods]
        ax.bar([i + offset * 0.25 for i in range(len(values))], values, width=0.25, label=label)
    ax.set_xticks([i + 0.25 for i in range(len(methods))], methods, rotation=20, ha="right")
    ax.set(ylabel="Milliseconds", title="Development — search latency, first load included")
    ax.legend()
    fig.tight_layout()
    path = output_dir / "latency_comparison.png"
    fig.savefig(path, dpi=180)
    plt.close(fig)
    outputs.append(path)
    languages = [
        r
        for r in rows
        if r["dimension"] == "language" and r["group"] in {"fr", "en"} and r["successful_queries"]
    ]
    available = [
        {r["k"] for r in languages if r["method"] == m and r["group"] == language}
        for m in methods
        for language in ("fr", "en")
    ]
    common = set.intersection(*available) if available else set()
    if common:
        k = max(common)
        fig, ax = plt.subplots(figsize=(10, 5))
        for offset, language in enumerate(("fr", "en")):
            points = [
                next(
                    r
                    for r in languages
                    if r["method"] == m and r["group"] == language and r["k"] == k
                )
                for m in methods
            ]
            ax.bar(
                [i + offset * 0.35 for i in range(len(methods))],
                [r["ndcg"] for r in points],
                width=0.35,
                label=language.upper(),
            )
        ax.set_xticks([i + 0.175 for i in range(len(methods))], methods, rotation=20, ha="right")
        ax.set(ylabel=f"nDCG@{k}", ylim=(0, 1.05), title="Development — FR/EN, common cutoff")
        ax.legend()
        fig.tight_layout()
        path = output_dir / "language_comparison.png"
        fig.savefig(path, dpi=180)
        plt.close(fig)
        outputs.append(path)
    return tuple(outputs)
