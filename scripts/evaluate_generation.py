"""Compare four generation systems only on reviewed data, with bounded API budgets."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter

from ecommerce_assistant.config import Settings
from ecommerce_assistant.evaluation.generation import (
    GeneratedSample,
    GroqGenerationJudge,
    score_generation,
)
from ecommerce_assistant.evaluation.runner import load_development_cases
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.rag.pipeline import generate_answer
from ecommerce_assistant.retrieval.dense import PolicySearchRequest
from ecommerce_assistant.services import qdrant_client, retrieval_service


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-api", action="store_true", required=True)
    parser.add_argument("--judge", action="store_true")
    parser.add_argument("--max-api-calls", type=int, default=20)
    parser.add_argument("--limit", type=int, default=2)
    parser.add_argument("--split", choices=("development", "test"), default="development")
    parser.add_argument("--frozen-config", type=Path)
    parser.add_argument("--local-path", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    settings = Settings(qdrant_local_path=args.local_path, groq_max_attempts=1)
    _, qrels, questions, excluded = load_development_cases(
        Path("evaluation/data"),
        settings.policies_manifest,
        settings.policies_registry,
        require_all_validated=True,
        split=args.split,
    )
    if args.split == "test":
        if args.frozen_config is None:
            parser.error("Final test needs the measured development run metadata")
        frozen = json.loads(args.frozen_config.read_text(encoding="utf-8"))
        if (
            frozen.get("split") != "development"
            or frozen.get("validation_status") != "MEASURED_DEVELOPMENT"
            or frozen.get("model") != settings.groq_model
            or frozen.get("parameters", {}).get("judge") != args.judge
            or frozen.get("parameters", {}).get("max_tokens") != settings.groq_max_tokens
            or frozen.get("manifest_sha256")
            != hashlib.sha256(settings.policies_manifest.read_bytes()).hexdigest()
        ):
            parser.error("Frozen generation configuration is incompatible")
    questions = questions[: args.limit]
    planned = len(questions) * 4 * (2 if args.judge else 1)
    if args.limit < 1 or not questions or planned > args.max_api_calls:
        parser.error("Selected systems/judge exceed the explicit API budget")
    if args.output.exists():
        parser.error("Choose a fresh output directory")
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_groq import ChatGroq
    from langsmith import tracing_context
    from pydantic import BaseModel

    class Baseline(BaseModel):
        answer: str
        abstained: bool

    baseline = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Answer in the user's language without access to documents. "
                "Abstain if the specific company's policy is unknown. No fabricated citations.",
            ),
            ("human", "{question}"),
        ]
    ) | ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0,
        max_tokens=settings.groq_max_tokens,
        timeout=30,
        max_retries=0,
    ).with_structured_output(Baseline, method="json_schema", strict=True)
    answers = json.loads(Path("evaluation/data/reference_answers.json").read_text(encoding="utf-8"))
    references = {a["question_id"]: a["answer"] for a in answers["answers"]}
    active = {c.metadata.chunk_id: c for c in read_active_chunks(settings.policies_registry)}
    judge = GroqGenerationJudge(settings) if args.judge else None
    client = qdrant_client(settings)
    service = retrieval_service(settings, client)
    rows = []
    try:
        for question in questions:
            relevance = {
                q.passage_id: q.relevance
                for q in qrels.qrels
                if q.question_id == question.question_id
            }
            for method in ("llm_without_rag", "dense", "hybrid", "hybrid_reranked"):
                started = perf_counter()
                record = {
                    "question_id": question.question_id,
                    "method": method,
                    "language": question.language,
                    "question": question.text,
                }
                try:
                    if method == "llm_without_rag":
                        with tracing_context(enabled=False):
                            answer = baseline.invoke(
                                {"question": question.text}, config={"callbacks": []}
                            )
                        sample = GeneratedSample(
                            answer=answer.answer,
                            status="insufficient_context" if answer.abstained else "answered",
                        )
                    else:
                        retrieval = service.search(
                            settings.policies_registry,
                            PolicySearchRequest(query=question.text, k=5),
                            method=method,
                        )
                        record["retrieval_provenance"] = {
                            key: retrieval.model_dump(mode="json")[key]
                            for key in (
                                "corpus_snapshot",
                                "dense_snapshot",
                                "sparse_snapshot",
                                "dense_embedding",
                                "sparse_embedding",
                                "reranking",
                                "rewrite",
                            )
                        }
                        answer = generate_answer(
                            retrieval,
                            active_chunks=tuple(active.values()),
                            embedding=service.embedder.spec,
                            settings=settings,
                        )
                        sample = GeneratedSample(
                            answer=answer.text,
                            status=answer.status,
                            contexts=tuple(h.chunk.text for h in retrieval.hits),
                            passage_ids=tuple(h.chunk.metadata.chunk_id for h in retrieval.hits),
                            citation_quotes=tuple(c.quote for c in answer.citations),
                            canonical_citations_valid=True if answer.citations else None,
                        )
                    record.update(sample.model_dump())
                    record["metrics"] = (
                        score_generation(
                            question.text,
                            references[question.question_id],
                            sample,
                            language=question.language,
                            relevance=relevance if method != "llm_without_rag" else None,
                            embedder=service.embedder,
                            judge=judge,
                        )
                        if question.answerability == "answerable" and sample.status != "error"
                        else None
                    )
                    record["expected_abstention"] = question.answerability == "unanswerable"
                    record["observed_abstention"] = sample.status == "insufficient_context"
                    record["error"] = None if sample.status != "error" else "generation_failed"
                except Exception as error:
                    record.update({"error": type(error).__name__, "metrics": None})
                record["elapsed_ms"] = (perf_counter() - started) * 1000
                rows.append(record)
    finally:
        client.close()
    args.output.mkdir(parents=True)
    metadata = {
        "execution_kind": "real",
        "export_status": "complete",
        "split": args.split,
        "scope": f"reviewed_{args.split}_generation",
        "model": settings.groq_model,
        "parameters": {
            "temperature": 0,
            "max_tokens": settings.groq_max_tokens,
            "planned_api_calls": planned,
            "judge": args.judge,
        },
        "validation_status": "UNVERIFIED"
        if any(r["error"] for r in rows)
        else ("MEASURED_TEST" if args.split == "test" else "MEASURED_DEVELOPMENT"),
        "semantic_metrics_are_not_lexical_correctness": True,
        "human_judge_agreement": "NOT_EVALUATED",
    }
    from ecommerce_assistant.evaluation.reporting import collect_run_metadata

    metadata.update(
        collect_run_metadata(
            Path("evaluation/data"), settings.policies_manifest, tuple(active.values())
        )
    )
    metadata["metric_convention"] = "macro_observed_metrics; null_missing; counts_in_summary"
    (args.output / "generation_results.json").write_text(
        json.dumps({"metadata": metadata, "queries": rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (args.output / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    with (args.output / "generation_per_query.csv").open(
        "w", encoding="utf-8", newline=""
    ) as output:
        fields = [
            "question_id",
            "method",
            "language",
            "error",
            "elapsed_ms",
            "exact_match",
            "token_f1",
            "rouge_l",
            "semantic_similarity",
            "faithfulness",
            "answer_relevancy",
            "answer_correctness",
            "context_precision",
            "context_recall",
            "citation_validity",
            "citation_support",
        ]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(
            {key: row.get(key, (row.get("metrics") or {}).get(key)) for key in fields}
            for row in rows
        )
    summaries = []
    for method in ("llm_without_rag", "dense", "hybrid", "hybrid_reranked"):
        selected = [row for row in rows if row["method"] == method]
        summary = {
            "method": method,
            "cases": len(selected),
            "technical_errors": sum(row["error"] is not None for row in selected),
            "abstentions": sum(row.get("observed_abstention", False) for row in selected),
        }
        for metric in (
            "exact_match",
            "token_f1",
            "rouge_l",
            "semantic_similarity",
            "faithfulness",
            "answer_relevancy",
            "answer_correctness",
            "context_precision",
            "context_recall",
            "citation_validity",
            "citation_support",
        ):
            values = [
                row["metrics"][metric]
                for row in selected
                if row.get("metrics") and row["metrics"].get(metric) is not None
            ]
            summary[metric] = sum(values) / len(values) if values else None
            summary[metric + "_observations"] = len(values)
        summaries.append(summary)
    with (args.output / "generation_summary.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    with (args.output / "judge_human_review.csv").open("w", encoding="utf-8", newline="") as output:
        fields = [
            "question_id",
            "method",
            "statement_index",
            "statement",
            "automatic_supported",
            "human_supported",
            "reviewer",
            "notes",
        ]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            metrics = row.get("metrics") or {}
            for index, (statement, supported) in enumerate(
                zip(
                    metrics.get("judge_statements", []),
                    metrics.get("judge_supported_statements", []),
                    strict=True,
                )
            ):
                writer.writerow(
                    {
                        "question_id": row["question_id"],
                        "method": row["method"],
                        "statement_index": index,
                        "statement": statement,
                        "automatic_supported": str(supported).lower(),
                    }
                )
    print(
        json.dumps(
            {"output": str(args.output), "samples": len(rows), "scientific_scope": "development"}
        )
    )


if __name__ == "__main__":
    main()
