"""Human-reviewed development benchmarking; test data never enters parameter selection."""

import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import Literal

from ecommerce_assistant.evaluation.dataset import (
    QrelsFile,
    QuestionRecord,
    QuestionsFile,
    ReferenceAnswersFile,
    validate_dataset,
)
from ecommerce_assistant.evaluation.metrics import (
    aggregate_ranking_metrics,
    calculate_ranking_metrics,
)
from ecommerce_assistant.evaluation.reporting import (
    collect_run_metadata,
    latency_statistics,
)
from ecommerce_assistant.evaluation.results import (
    EVALUATION_CUTOFFS as EVALUATION_CUTOFFS,
)
from ecommerce_assistant.evaluation.results import (
    R11C_VARIANTS as R11C_VARIANTS,
)
from ecommerce_assistant.evaluation.results import (
    EvaluationVariant,
    MethodEvaluation,
    QueryEvaluation,
    RetrievalEvaluationReport,
)
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.retrieval.advanced import AdvancedPolicyRetrievalService
from ecommerce_assistant.retrieval.dense import PolicySearchRequest, PolicySearchResponse
from ecommerce_assistant.retrieval.hybrid import HybridSearchConfig, PolicyRetrievalService
from ecommerce_assistant.retrieval.snapshot import corpus_fingerprint


def load_development_cases(
    data_dir: Path,
    manifest_path: Path,
    registry_path: Path,
    *,
    require_all_validated: bool = False,
    split: Literal["development", "test"] = "development",
) -> tuple[QuestionsFile, QrelsFile, tuple[QuestionRecord, ...], int]:
    """Validate references, then select only fully reviewed development questions."""
    validate_dataset(data_dir, manifest_path, registry_path)
    questions = QuestionsFile.model_validate_json(
        (data_dir / "questions.json").read_text(encoding="utf-8")
    )
    qrels = QrelsFile.model_validate_json((data_dir / "qrels.json").read_text(encoding="utf-8"))
    answers = ReferenceAnswersFile.model_validate_json(
        (data_dir / "reference_answers.json").read_text(encoding="utf-8")
    )
    answers_by_id = {a.question_id: a for a in answers.answers}
    statuses: dict[str, list[str]] = {}
    for qrel in qrels.qrels:
        statuses.setdefault(qrel.question_id, []).append(qrel.human_review_status)
    development = [q for q in questions.questions if q.split == split]
    validated = tuple(
        q
        for q in development
        if q.human_review_status == "HUMAN_VALIDATED"
        and answers_by_id[q.question_id].human_review_status == "HUMAN_VALIDATED"
        and all(s == "HUMAN_VALIDATED" for s in statuses.get(q.question_id, []))
    )
    if not validated:
        raise ValueError(f"No fully human-validated {split} questions are available for evaluation")
    excluded = len(development) - len(validated)
    if require_all_validated and excluded:
        raise ValueError(f"All {split} annotations must be human validated")
    return questions, qrels, validated, excluded


def _verify_provenance(
    response: PolicySearchResponse,
    request: PolicySearchRequest,
    method: str,
    expected_corpus: str,
    provenance: dict,
) -> None:
    """Abort an entire run on mixed corpora/contracts instead of averaging them."""
    if response.query != request.query or response.method != method:
        raise ValueError("Evaluation response changed the original question or method")
    if response.filters.category != request.category:
        raise ValueError("Evaluation response changed the common category filter")
    if response.corpus_snapshot != expected_corpus:
        raise ValueError("Evaluation results span incompatible active corpora")
    names = ["corpus_snapshot"]
    if method in {"dense", "hybrid", "hybrid_reranked"}:
        names += ["dense_snapshot", "dense_embedding"]
    if method in {"sparse", "hybrid", "hybrid_reranked"}:
        names += ["sparse_snapshot", "sparse_embedding"]
    for name in names:
        value = getattr(response, name)
        if value is None:
            raise ValueError("Retrieval result is missing snapshot provenance")
        if name in provenance and provenance[name] != value:
            raise ValueError("Inference contract or snapshot changed during evaluation")
        provenance[name] = value
    if method == "hybrid_reranked":
        if response.reranking is None:
            raise ValueError("Reranking trace is missing")
        spec = response.reranking.spec
        if "reranker_spec" in provenance and provenance["reranker_spec"] != spec:
            raise ValueError("Reranker inference contract changed during evaluation")
        provenance["reranker_spec"] = spec


def _mean(records: list[QueryEvaluation], field: str) -> float | None:
    values = [getattr(q, field) for q in records if getattr(q, field) is not None]
    return sum(values) / len(values) if values else None


def run_retrieval_evaluation(
    data_dir: Path,
    manifest_path: Path,
    registry_path: Path,
    search: Callable[..., PolicySearchResponse],
    config: HybridSearchConfig | None = None,
    *,
    variants: tuple[EvaluationVariant, ...] = ("dense", "sparse", "hybrid"),
    reranker_candidates: int | None = None,
    cutoffs: tuple[int, ...] = EVALUATION_CUTOFFS,
    planned_context_k: int = 5,
    execution_kind: Literal["fixture", "real"] = "fixture",
    require_all_validated: bool = False,
    abstention_evaluator: Callable[[str, PolicySearchResponse], str] | None = None,
    clock: Callable[[], float] | None = None,
    execution_parameters: dict | None = None,
    split: Literal["development", "test"] = "development",
    frozen_configuration: Path | None = None,
) -> RetrievalEvaluationReport:
    """Search once at maximum supported K; slice the same ranked list for all cutoffs.

    Technical failures are exported and excluded from ranking averages, with counts.
    No retrieval-empty heuristic is treated as a generative abstention.
    """
    if split not in {"development", "test"}:
        raise ValueError("Unknown evaluation split")
    if split == "test" and frozen_configuration is None:
        raise ValueError("Final test evaluation requires frozen measured development configuration")
    if execution_kind not in {"fixture", "real"}:
        raise ValueError("execution_kind must be fixture or real")
    if not variants or len(set(variants)) != len(variants):
        raise ValueError("Evaluation variants must be nonempty and unique")
    if any(v not in R11C_VARIANTS for v in variants):
        raise ValueError("Unknown evaluation variant")
    if (
        not cutoffs
        or any(type(k) is not int or not 1 <= k <= 100 for k in cutoffs)
        or tuple(sorted(set(cutoffs))) != cutoffs
    ):
        raise ValueError("Cutoffs must be increasing unique integers from 1 to 100")
    if type(planned_context_k) is not int or not 1 <= planned_context_k <= 100:
        raise ValueError("planned_context_k must be an integer from 1 to 100")
    if reranker_candidates is not None and (
        type(reranker_candidates) is not int or not 1 <= reranker_candidates <= 100
    ):
        raise ValueError("Invalid reranker candidate budget")
    questions_file, qrels_file, validated, excluded = load_development_cases(
        data_dir,
        manifest_path,
        registry_path,
        require_all_validated=require_all_validated,
        split=split,
    )
    qrels_by_question: dict[str, dict[str, int]] = {}
    for qrel in qrels_file.qrels:
        qrels_by_question.setdefault(qrel.question_id, {})[qrel.passage_id] = qrel.relevance
    chunks = read_active_chunks(registry_path)
    expected_corpus = corpus_fingerprint(chunks)
    config = config or HybridSearchConfig()
    metadata = collect_run_metadata(data_dir, manifest_path, chunks)
    parameters = {
        "variants": list(variants),
        "cutoffs": list(cutoffs),
        "planned_context_k": planned_context_k,
        "abstention_evaluation": abstention_evaluator is not None,
        "rrf": config.model_dump(),
        "reranker_candidates": reranker_candidates,
        "require_all_validated": require_all_validated,
        "execution": execution_parameters or {},
    }
    if split == "test":
        frozen_bytes = frozen_configuration.read_bytes()
        frozen = json.loads(frozen_bytes)
        if (
            frozen.get("split") != "development"
            or frozen.get("execution_kind") != "real"
            or frozen.get("validation_status") != "MEASURED_DEVELOPMENT"
        ):
            raise ValueError("Frozen configuration must come from a measured development run")
        expected = frozen.get("parameters", {})
        for key in (
            "variants",
            "cutoffs",
            "planned_context_k",
            "rrf",
            "reranker_candidates",
            "execution",
        ):
            if json.dumps(expected.get(key), sort_keys=True) != json.dumps(
                parameters.get(key), sort_keys=True
            ):
                raise ValueError("Test configuration differs from frozen development parameters")
        metadata["frozen_configuration_sha256"] = hashlib.sha256(frozen_bytes).hexdigest()
    metadata["evaluation_split"] = split
    timer = clock or perf_counter
    records: list[QueryEvaluation] = []
    methods = []
    provenance: dict = {}
    if split == "test":
        if (
            frozen.get("dataset_id") != questions_file.dataset_id
            or frozen.get("corpus_snapshot") != expected_corpus
            or frozen.get("annotation_sha256") != metadata["annotation_sha256"]
        ):
            raise ValueError("Final test corpus or annotations differ from frozen development")
        provenance.update(
            {
                name: frozen[name]
                for name in ("dense_snapshot", "sparse_snapshot")
                if frozen.get(name) is not None
            }
        )
    answerable_count = sum(q.answerability == "answerable" for q in validated)
    for variant in variants:
        reranked = variant.startswith("hybrid_reranked")
        rewritten = variant == "hybrid_reranked_rewritten"
        method = "hybrid_reranked" if reranked else variant
        supported = tuple(
            k
            for k in cutoffs
            if not reranked or reranker_candidates is None or k <= reranker_candidates
        )
        if not supported:
            raise ValueError("No requested cutoff fits the reranker candidate budget")
        for question in validated:
            request = PolicySearchRequest(
                query=question.text, category=question.category, k=max(supported)
            )
            common = dict(
                question_id=question.question_id,
                question=question.text,
                language=question.language,
                category=question.category,
                question_type=question.question_type,
                answerability=question.answerability,
                method=variant,
                cutoffs=supported,
                requested_k=request.k,
                planned_context_k=planned_context_k,
            )
            if question.answerability == "unanswerable" and abstention_evaluator is None:
                records.append(QueryEvaluation(**common, status="not_evaluated"))
                continue
            started = timer()
            try:
                if rewritten:
                    response = search(registry_path, request, method=method, rewrite=True)
                else:
                    response = search(registry_path, request, method=method)
            except Exception as error:
                records.append(
                    QueryEvaluation(
                        **common,
                        status="error",
                        error_code="retrieval_failure",
                        exception_type=type(error).__name__,
                        latency_ms=max(0, (timer() - started) * 1000),
                    )
                )
                continue
            elapsed = max(0, (timer() - started) * 1000)
            # Mismatched snapshots/configurations invalidate the complete run.
            _verify_provenance(response, request, method, expected_corpus, provenance)
            if rewritten:
                if response.rewrite is None or response.rewrite.status == "disabled":
                    raise ValueError("Requested rewrite trace is missing")
                model = response.rewrite.model
                if "rewrite_model" in provenance and provenance["rewrite_model"] != model:
                    raise ValueError("Rewrite model changed during evaluation")
                provenance["rewrite_model"] = model
            ids = tuple(h.chunk.metadata.chunk_id for h in response.hits)
            timings = dict(
                latency_ms=elapsed,
                retrieval_ms=response.retrieval_ms
                if response.retrieval_ms is not None
                else elapsed
                if response.reranking is None
                and (response.rewrite is None or response.rewrite.status == "disabled")
                else None,
                reranking_ms=response.reranking.latency_ms if response.reranking else None,
                rewriting_ms=response.rewrite.latency_ms if rewritten else None,
                rewrite_status=response.rewrite.status if rewritten else None,
                retrieval=response,
            )
            try:
                if len(ids) > request.k:
                    raise ValueError("Too many passages returned")
                metrics = (
                    calculate_ranking_metrics(
                        ids, qrels_by_question[question.question_id], cutoffs=supported
                    )
                    if question.answerability == "answerable"
                    else None
                )
            except ValueError as error:
                records.append(
                    QueryEvaluation(
                        **common,
                        **timings,
                        status="error",
                        error_code="invalid_ranking",
                        exception_type=type(error).__name__,
                    )
                )
                continue
            abstention_status = "not_evaluated"
            if question.answerability == "unanswerable":
                try:
                    state = abstention_evaluator(question.text, response)
                    if state not in {"insufficient_context", "answered"}:
                        raise ValueError("Abstention evaluator did not return a valid answer state")
                    abstention_status = (
                        "abstained" if state == "insufficient_context" else "answered"
                    )
                except Exception as error:
                    records.append(
                        QueryEvaluation(
                            **common,
                            **timings,
                            status="error",
                            error_code="abstention_failure",
                            exception_type=type(error).__name__,
                            abstention_status="error",
                        )
                    )
                    continue
            records.append(
                QueryEvaluation(
                    **common,
                    **timings,
                    status="success",
                    metrics=metrics,
                    planned_context_ids=ids[:planned_context_k],
                    abstention_status=abstention_status,
                )
            )
        selected = [q for q in records if q.method == variant]
        successful_metrics = [q.metrics for q in selected if q.metrics is not None]
        distribution = latency_statistics(
            [q.latency_ms for q in selected if q.latency_ms is not None]
        )
        methods.append(
            MethodEvaluation(
                method=variant,
                answerable_queries=answerable_count,
                successful_answerable_queries=len(successful_metrics),
                errors=sum(q.status == "error" for q in selected),
                metrics=aggregate_ranking_metrics(successful_metrics)
                if successful_metrics
                else None,
                mean_latency_ms=distribution["mean"],
                median_latency_ms=distribution["median"],
                p95_latency_ms=distribution["p95"],
                mean_retrieval_ms=_mean(selected, "retrieval_ms"),
                mean_reranking_ms=_mean(selected, "reranking_ms"),
                mean_rewriting_ms=_mean(selected, "rewriting_ms"),
                rewrite_fallbacks=sum(q.rewrite_status == "fallback" for q in selected),
            )
        )
    if corpus_fingerprint(read_active_chunks(registry_path)) != expected_corpus:
        raise ValueError("Active corpus changed during evaluation")
    from ecommerce_assistant.evaluation.reporting import annotation_hashes

    if annotation_hashes(data_dir) != metadata["annotation_sha256"]:
        raise ValueError("Annotations changed during evaluation")
    if hashlib.sha256(manifest_path.read_bytes()).hexdigest() != metadata["manifest_sha256"]:
        raise ValueError("Source manifest changed during evaluation")
    measured = (
        execution_kind == "real"
        and not excluded
        and any(q.status == "success" for q in records)
        and not any(q.status == "error" for q in records)
    )
    metadata.update(
        {
            "parameters": parameters,
            "execution_kind": execution_kind,
            "metric_scope": "successful_answerable_attempts_only",
            "abstention_available": abstention_evaluator is not None,
            "annotation_status": "HUMAN_VALIDATED_SELECTED_DEVELOPMENT",
        }
    )
    return RetrievalEvaluationReport(
        dataset_id=questions_file.dataset_id,
        split=split,
        cutoffs=cutoffs,
        validated_question_ids=tuple(q.question_id for q in validated),
        answerable_questions=answerable_count,
        unanswerable_questions=len(validated) - answerable_count,
        excluded_pending_human_review=excluded,
        **provenance,
        dense_candidates=config.dense_candidates,
        sparse_candidates=config.sparse_candidates,
        rrf_constant=config.rrf_constant,
        reranker_candidates=reranker_candidates,
        execution_kind=execution_kind,
        validation_status=("MEASURED_TEST" if split == "test" else "MEASURED_DEVELOPMENT")
        if measured
        else "UNVERIFIED",
        methods=tuple(methods),
        queries=tuple(records),
        run_metadata=metadata,
    )


def run_indexed_retrieval_evaluation(
    data_dir: Path,
    manifest_path: Path,
    registry_path: Path,
    service: PolicyRetrievalService | AdvancedPolicyRetrievalService,
    **options,
) -> RetrievalEvaluationReport:
    """Reuse indexed services; preserve exact execution parameters in metadata."""
    advanced = isinstance(service, AdvancedPolicyRetrievalService)
    execution = {}
    if advanced:
        execution = {
            "reranking": service.reranker.config.model_dump(),
            "reranker_spec": service.reranker.spec.model_dump(),
            "rewrite_model": service.rewriter.settings.groq_model,
            "rewrite_timeout_seconds": service.rewriter.settings.rewrite_timeout_seconds,
            "rewrite_strategy": "extractive_additive",
            "rewrite_max_calls": 1,
            "rewrite_max_tokens": 512,
            "rewrite_temperature": 0,
            "generation": {
                "model": service.rewriter.settings.groq_model,
                "temperature": service.rewriter.settings.groq_temperature,
                "max_tokens": service.rewriter.settings.groq_max_tokens,
                "max_attempts": service.rewriter.settings.groq_max_attempts,
                "timeout_seconds": service.rewriter.settings.groq_timeout_seconds,
                "context_max_chars": service.rewriter.settings.rag_context_max_chars,
            },
        }
    return run_retrieval_evaluation(
        data_dir,
        manifest_path,
        registry_path,
        service.search,
        service.config,
        variants=R11C_VARIANTS if advanced else ("dense", "sparse", "hybrid"),
        reranker_candidates=service.reranker.config.candidates if advanced else None,
        execution_parameters=execution,
        **options,
    )
