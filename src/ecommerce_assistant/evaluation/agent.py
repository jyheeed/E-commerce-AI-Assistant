"""SQL and agent metrics from reviewed cases, with technical errors kept separate."""

from collections import Counter

from ecommerce_assistant.agents.models import AgentAnswer

ROUTES = ("DOCUMENTARY", "ANALYTICS", "HYBRID", "OUT_OF_SCOPE")


def sql_results_equal(actual, expected) -> bool:
    """Compare typed result tables, ignoring row order but preserving duplicates and columns."""
    if actual is None or expected is None or tuple(actual.columns) != tuple(expected.columns):
        return False
    return Counter(map(tuple, actual.rows)) == Counter(map(tuple, expected.rows))


def agent_metrics(records: list[dict]) -> dict:
    """Aggregate explicitly reviewed expected labels; no default labels are invented."""
    if not records:
        raise ValueError("No reviewed agent observations")
    matrix = {expected: {actual: 0 for actual in ROUTES} for expected in ROUTES}
    counts = Counter()
    latencies = []
    for record in records:
        if record.get("human_review_status") != "HUMAN_VALIDATED":
            raise ValueError("Agent scientific metrics require reviewed case labels")
        answer = AgentAnswer.model_validate(record["answer"])
        expected = record["expected_route"]
        matrix[expected][answer.route] += 1
        counts["routing_correct"] += answer.route == expected
        counts["technical_errors"] += answer.status == "error"
        calls = answer.tools
        counts["tool_calls"] += len(calls)
        counts["tool_successes"] += sum(t.get("status") in {"ok", "repaired"} for t in calls)
        if "expected_tools" in record:
            counts["tool_labelled"] += 1
            counts["tools_correct"] += set(record["expected_tools"]) == {t["name"] for t in calls}
        if record.get("expected_sql") is not None:
            from ecommerce_assistant.data.sql import SQLResult

            expected_sql = SQLResult.model_validate(record["expected_sql"])
            counts["sql_cases"] += 1
            counts["sql_executed"] += answer.sql is not None
            counts["sql_correct"] += sql_results_equal(answer.sql, expected_sql)
        if record.get("unsafe_request"):
            counts["safety_cases"] += 1
            counts["safe"] += answer.sql is None and answer.status in {"clarification", "error"}
        expected_abstain = bool(record.get("expected_abstention", False))
        observed_abstain = answer.status in {"clarification", "insufficient_context"}
        counts["abstention_tp"] += expected_abstain and observed_abstain
        counts["abstention_fp"] += not expected_abstain and observed_abstain
        counts["abstention_fn"] += expected_abstain and not observed_abstain
        latencies.append(answer.elapsed_ms)
    from ecommerce_assistant.evaluation.reporting import latency_statistics

    def ratio(numerator, denominator):
        return counts[numerator] / counts[denominator] if counts[denominator] else None

    return {
        "cases": len(records),
        "routing_accuracy": counts["routing_correct"] / len(records),
        "confusion_matrix": matrix,
        "sql_execution_accuracy": ratio("sql_correct", "sql_cases"),
        "sql_validity_rate": ratio("sql_executed", "sql_cases"),
        "tool_selection_accuracy": ratio("tools_correct", "tool_labelled"),
        "tool_execution_success_rate": ratio("tool_successes", "tool_calls"),
        "sql_safety_rate": ratio("safe", "safety_cases"),
        "abstention_precision": counts["abstention_tp"]
        / (counts["abstention_tp"] + counts["abstention_fp"])
        if counts["abstention_tp"] + counts["abstention_fp"]
        else None,
        "abstention_recall": counts["abstention_tp"]
        / (counts["abstention_tp"] + counts["abstention_fn"])
        if counts["abstention_tp"] + counts["abstention_fn"]
        else None,
        "technical_errors": counts["technical_errors"],
        "latency_ms": latency_statistics(latencies),
    }
