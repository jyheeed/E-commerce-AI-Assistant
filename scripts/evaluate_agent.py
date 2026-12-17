"""Evaluate reviewed SQL/agent cases; reference answers are computed on the same read-only DB."""

import argparse
import asyncio
import hashlib
import json
from pathlib import Path

from ecommerce_assistant.agents.runtime import AgentRuntime
from ecommerce_assistant.config import Settings
from ecommerce_assistant.data.sql import SecureSQLService, SQLRequest
from ecommerce_assistant.evaluation.agent import agent_metrics


async def run(settings, cases, live):
    runtime = AgentRuntime(settings, live=live, method="hybrid_reranked")
    records = []
    for case in cases:
        answer = await runtime.answer(case["question"])
        expected = None
        if case.get("reference_sql"):
            expected = (
                SecureSQLService(settings.sqlite_path)
                .execute(SQLRequest(sql=case["reference_sql"]))
                .model_dump(mode="json")
            )
        records.append({**case, "answer": answer.model_dump(mode="json"), "expected_sql": expected})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=Path("evaluation/data/agent_cases.json"))
    parser.add_argument("--split", choices=("development", "test"), default="development")
    parser.add_argument("--frozen-config", type=Path)
    parser.add_argument("--local-path", type=Path)
    parser.add_argument("--allow-api", action="store_true")
    parser.add_argument("--max-api-calls", type=int, default=20)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    dataset = json.loads(args.cases.read_text(encoding="utf-8"))
    cases = [c for c in dataset["cases"] if c["split"] == args.split]
    if not cases or any(c["human_review_status"] != "HUMAN_VALIDATED" for c in cases):
        parser.error("Review all development agent labels before scientific evaluation")
    if args.allow_api and len(cases) * 4 > args.max_api_calls:
        parser.error("Conservative per-question API budget exceeds authorized cap")
    settings = Settings(qdrant_local_path=args.local_path)
    cases_hash = hashlib.sha256(args.cases.read_bytes()).hexdigest()
    if args.split == "test":
        if args.frozen_config is None:
            parser.error("Final test requires frozen development metadata")
        frozen = json.loads(args.frozen_config.read_text(encoding="utf-8"))
        if (
            frozen.get("split") != "development"
            or frozen.get("validation_status") != "MEASURED_DEVELOPMENT"
            or frozen.get("live") != args.allow_api
            or frozen.get("model") != settings.groq_model
            or frozen.get("agent_cases_sha256") != cases_hash
            or frozen.get("retrieval_method") != "hybrid_reranked"
            or frozen.get("planned_context_k") != 5
        ):
            parser.error("Frozen agent configuration does not match")
    if args.output.exists():
        parser.error("Choose a new output directory")
    records = asyncio.run(run(settings, cases, args.allow_api))
    report = {
        "scope": f"reviewed_{args.split}_agent",
        "mode": "live" if args.allow_api else "offline_catalog",
        "metrics": agent_metrics(records),
        "queries": records,
    }
    from ecommerce_assistant.evaluation.reporting import collect_run_metadata
    from ecommerce_assistant.ingestion.registry import read_active_chunks

    report["metadata"] = collect_run_metadata(
        Path("evaluation/data"),
        settings.policies_manifest,
        read_active_chunks(settings.policies_registry),
    )
    report["metadata"].update(
        {
            "split": args.split,
            "execution_kind": "real",
            "export_status": "complete",
            "validation_status": (
                "MEASURED_TEST" if args.split == "test" else "MEASURED_DEVELOPMENT"
            )
            if not report["metrics"]["technical_errors"]
            else "UNVERIFIED",
            "live": args.allow_api,
            "model": settings.groq_model,
            "agent_cases_sha256": cases_hash,
            "metric_convention": "agent_denominators_explicit; SQL unordered multiset",
            "retrieval_method": "hybrid_reranked",
            "planned_context_k": 5,
        }
    )
    args.output.mkdir(parents=True)
    (args.output / "agent_results.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (args.output / "run_metadata.json").write_text(
        json.dumps(report["metadata"], indent=2), encoding="utf-8"
    )
    import csv

    with (args.output / "agent_per_query.csv").open("w", encoding="utf-8", newline="") as output:
        fields = ["question_id", "expected_route", "actual_route", "status", "elapsed_ms"]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(
            {
                "question_id": row["question_id"],
                "expected_route": row["expected_route"],
                "actual_route": row["answer"]["route"],
                "status": row["answer"]["status"],
                "elapsed_ms": row["answer"]["elapsed_ms"],
            }
            for row in records
        )
    print(json.dumps({"output": str(args.output), "cases": len(cases)}))


if __name__ == "__main__":
    main()
