"""Deterministic ranking metrics for later, human-reviewed retrieval evaluations."""

import math
from collections.abc import Mapping, Sequence

from pydantic import BaseModel, ConfigDict, Field


class CutoffMetrics(BaseModel):
    """Standard binary metrics and graded nDCG at one retrieval cutoff."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    k: int = Field(gt=0)
    hit: float = Field(ge=0, le=1)
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)
    ndcg: float = Field(ge=0, le=1)
    mrr: float = Field(default=0, ge=0, le=1)
    average_precision: float = Field(default=0, ge=0, le=1)


class RankingMetrics(BaseModel):
    """Per-query metrics for one answerable query; unanswerable queries are excluded."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    mrr: float = Field(ge=0, le=1)
    average_precision: float = Field(ge=0, le=1)
    at_k: tuple[CutoffMetrics, ...]


class AggregatedRankingMetrics(BaseModel):
    """Macro-averaged retrieval metrics over answerable queries."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    queries: int = Field(gt=0)
    mrr: float = Field(ge=0, le=1)
    mean_average_precision: float = Field(ge=0, le=1)
    at_k: tuple[CutoffMetrics, ...]


def _dcg(grades: Sequence[int]) -> float:
    return sum((2**grade - 1) / math.log2(rank + 2) for rank, grade in enumerate(grades))


def aggregate_ranking_metrics(
    query_metrics: Sequence[RankingMetrics],
) -> AggregatedRankingMetrics:
    """Macro-average per-query results; mean average precision is MAP."""
    if not query_metrics:
        raise ValueError("At least one answerable query is required for aggregation")
    cutoffs = tuple(metric.k for metric in query_metrics[0].at_k)
    if any(tuple(item.k for item in metric.at_k) != cutoffs for metric in query_metrics):
        raise ValueError("All query metrics must use the same cutoffs")
    query_count = len(query_metrics)

    def mean(values: Sequence[float]) -> float:
        return sum(values) / len(values)

    averaged_cutoffs = tuple(
        CutoffMetrics(
            k=k,
            hit=mean([metric.at_k[index].hit for metric in query_metrics]),
            precision=mean([metric.at_k[index].precision for metric in query_metrics]),
            recall=mean([metric.at_k[index].recall for metric in query_metrics]),
            f1=mean([metric.at_k[index].f1 for metric in query_metrics]),
            ndcg=mean([metric.at_k[index].ndcg for metric in query_metrics]),
            mrr=mean([metric.at_k[index].mrr for metric in query_metrics]),
            average_precision=mean(
                [metric.at_k[index].average_precision for metric in query_metrics]
            ),
        )
        for index, k in enumerate(cutoffs)
    )
    return AggregatedRankingMetrics(
        queries=query_count,
        mrr=mean([metric.mrr for metric in query_metrics]),
        mean_average_precision=mean([metric.average_precision for metric in query_metrics]),
        at_k=averaged_cutoffs,
    )


def calculate_ranking_metrics(
    ranked_passage_ids: Sequence[str],
    relevance_by_passage: Mapping[str, int],
    *,
    cutoffs: Sequence[int] = (1, 3, 5, 10),
) -> RankingMetrics:
    """Calculate Hit/Precision/Recall/F1/nDCG@K, MRR and AP for one query.

    Qrel grades 1–3 are relevant; omitted passages have grade zero. Queries with no
    relevant qrels are rejected so unanswerable cases cannot distort retrieval scores.
    """
    if not relevance_by_passage or not any(grade > 0 for grade in relevance_by_passage.values()):
        raise ValueError("Ranking metrics require at least one relevant passage")
    if any(grade not in {0, 1, 2, 3} for grade in relevance_by_passage.values()):
        raise ValueError("Relevance grades must be in the range 0–3")
    if len(set(ranked_passage_ids)) != len(ranked_passage_ids):
        raise ValueError("Ranked passage IDs must be unique")
    if (
        not cutoffs
        or any(type(k) is not int or k <= 0 for k in cutoffs)
        or len(set(cutoffs)) != len(cutoffs)
    ):
        raise ValueError("Cutoffs must be unique positive integers")

    grades = [relevance_by_passage.get(passage_id, 0) for passage_id in ranked_passage_ids]
    relevant_total = sum(grade > 0 for grade in relevance_by_passage.values())
    first_relevant_rank = next(
        (rank for rank, grade in enumerate(grades, start=1) if grade > 0), None
    )
    mrr = 0.0 if first_relevant_rank is None else 1.0 / first_relevant_rank

    relevant_seen = 0
    precision_sum = 0.0
    for rank, grade in enumerate(grades, start=1):
        if grade > 0:
            relevant_seen += 1
            precision_sum += relevant_seen / rank
    average_precision = precision_sum / relevant_total

    ideal_grades = sorted(relevance_by_passage.values(), reverse=True)
    cutoff_results = []
    for k in cutoffs:
        top_grades = grades[:k]
        retrieved_relevant = sum(grade > 0 for grade in top_grades)
        precision = retrieved_relevant / k
        recall = retrieved_relevant / relevant_total
        f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
        ideal_dcg = _dcg(ideal_grades[:k])
        ndcg = 0.0 if ideal_dcg == 0 else _dcg(top_grades) / ideal_dcg
        relevant_seen_at_k = 0
        precision_sum_at_k = 0.0
        for rank, grade in enumerate(top_grades, start=1):
            if grade > 0:
                relevant_seen_at_k += 1
                precision_sum_at_k += relevant_seen_at_k / rank
        cutoff_results.append(
            CutoffMetrics(
                k=k,
                hit=float(retrieved_relevant > 0),
                precision=precision,
                recall=recall,
                f1=f1,
                ndcg=ndcg,
                mrr=mrr if first_relevant_rank is not None and first_relevant_rank <= k else 0,
                average_precision=precision_sum_at_k / relevant_total,
            )
        )
    return RankingMetrics(
        mrr=mrr,
        average_precision=average_precision,
        at_k=tuple(cutoff_results),
    )
