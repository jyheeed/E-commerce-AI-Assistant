"""Compare existing Dense, BM25 and Hybrid snapshots on validated development data."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder
from ecommerce_assistant.embeddings.sparse import FastEmbedSparseEmbedder
from ecommerce_assistant.evaluation.reporting import export_evaluation
from ecommerce_assistant.evaluation.runner import (
    load_development_cases,
    run_indexed_retrieval_evaluation,
)
from ecommerce_assistant.retrieval.advanced import AdvancedPolicyRetrievalService
from ecommerce_assistant.retrieval.dense import DensePolicyIndex
from ecommerce_assistant.retrieval.hybrid import PolicyRetrievalService
from ecommerce_assistant.retrieval.reranking import CrossEncoderReranker
from ecommerce_assistant.retrieval.rewriting import QueryRewriter
from ecommerce_assistant.retrieval.sparse import SparsePolicyIndex


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("evaluation/data"))
    parser.add_argument("--manifest", type=Path, default=Path("data/policies/manifest.json"))
    parser.add_argument(
        "--registry", type=Path, default=Path("data/processed/policies/registry.sqlite3")
    )
    parser.add_argument("--include-r11c", action="store_true")
    parser.add_argument("--allow-rewrite-api", action="store_true")
    parser.add_argument("--evaluate-abstention", action="store_true")
    parser.add_argument("--allow-generation-api", action="store_true")
    parser.add_argument("--split", choices=("development", "test"), default="development")
    parser.add_argument("--frozen-config", type=Path)
    parser.add_argument("--local-path", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--cutoffs", type=int, nargs="+", default=[1, 3, 5, 10])
    parser.add_argument("--context-k", type=int, default=5)
    args = parser.parse_args()
    if args.include_r11c and not args.allow_rewrite_api:
        parser.error("Five-configuration evaluation requires explicit --allow-rewrite-api")
    if args.evaluate_abstention and not args.allow_generation_api:
        parser.error("Abstention generation requires explicit --allow-generation-api")
    # Refuse unreviewed data before Qdrant client creation, model load or any API call.
    try:
        load_development_cases(
            args.data_dir,
            args.manifest,
            args.registry,
            require_all_validated=True,
            split=args.split,
        )
    except ValueError as error:
        parser.error(str(error))
    output = args.output or Path("benchmarks/results") / (
        "retrieval-" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    )
    if output.exists():
        parser.error("Output directory already exists; choose a fresh run directory")
    if args.split == "test" and args.frozen_config is None:
        parser.error("Final test evaluation requires --frozen-config from development")
    settings = Settings(qdrant_local_path=args.local_path)
    from ecommerce_assistant.services import qdrant_client

    client = qdrant_client(settings)
    try:
        service = PolicyRetrievalService(
            DensePolicyIndex(
                client,
                SentenceTransformerEmbedder(settings),
                settings.qdrant_collection,
            ),
            SparsePolicyIndex(
                client,
                FastEmbedSparseEmbedder(settings),
                f"{settings.qdrant_collection}_sparse",
            ),
        )
        if args.include_r11c:
            service = AdvancedPolicyRetrievalService(
                service,
                CrossEncoderReranker(settings),
                QueryRewriter(settings, allow_api=args.allow_rewrite_api),
            )
        abstention_evaluator = None
        if args.evaluate_abstention:
            from ecommerce_assistant.ingestion.registry import read_active_chunks
            from ecommerce_assistant.rag.pipeline import generate_answer

            def abstention_evaluator(question: str, response):
                """Reuse canonical generation only for unanswerable development cases."""
                limited = response.model_copy(update={"hits": response.hits[: args.context_k]})
                return generate_answer(
                    limited,
                    active_chunks=read_active_chunks(args.registry),
                    embedding=service.embedder.spec,
                    settings=settings,
                ).status

        report = run_indexed_retrieval_evaluation(
            args.data_dir,
            args.manifest,
            args.registry,
            service,
            execution_kind="real",
            require_all_validated=True,
            cutoffs=tuple(args.cutoffs),
            planned_context_k=args.context_k,
            split=args.split,
            frozen_configuration=args.frozen_config,
            abstention_evaluator=abstention_evaluator,
        )
        export_evaluation(report, output)
        errors = sum(method.errors for method in report.methods)
        print(
            json.dumps(
                {
                    "output": str(output),
                    "validation_status": report.validation_status,
                    "errors": errors,
                    "split": report.split,
                },
                ensure_ascii=False,
            )
        )
        return int(errors > 0)
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())
