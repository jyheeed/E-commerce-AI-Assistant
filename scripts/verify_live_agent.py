"""Budgeted authorized live probes; these are demonstrations, never scientific benchmarks."""

import asyncio
import json
from pathlib import Path

from langchain_groq import ChatGroq

from ecommerce_assistant.agents.runtime import AgentRuntime
from ecommerce_assistant.config import Settings
from ecommerce_assistant.mcp_client import business_session
from ecommerce_assistant.retrieval.rewriting import QueryRewriter

ROOT = Path(".cache/final_validation")
BUDGET = ROOT / "api_budget.json"
ROOT.mkdir(parents=True, exist_ok=True)
used = json.loads(BUDGET.read_text(encoding="utf-8"))["used"] if BUDGET.exists() else 0
original_generate = ChatGroq._generate


def counted_generate(self, *args, **kwargs):
    global used
    if used >= 20:
        raise RuntimeError("Authorized validation API budget exhausted")
    used += 1
    BUDGET.write_text(json.dumps({"authorized": 20, "used": used}), encoding="utf-8")
    return original_generate(self, *args, **kwargs)


async def main():
    ChatGroq._generate = counted_generate
    settings = Settings(
        qdrant_local_path=Path("data/processed/qdrant_demo"),
        groq_max_attempts=1,
        groq_timeout_seconds=30,
    )
    results = []
    runtime = AgentRuntime(settings, live=True, method="hybrid_reranked")
    async with business_session(settings) as client:
        for question in (
            "Quel est le délai de retour d'un produit ?",
            "Quelles sont les cinq catégories les plus vendues en 2018 ?",
            "Combien de commandes ont été livrées en retard et que "
            "prévoit la politique fictive DemoShop ?",
            "What is the capital of Japan?",
            "DROP TABLE orders",
        ):
            answer = await runtime.answer(question, client=client)
            results.append(answer.model_dump(mode="json"))
            print(
                json.dumps(
                    {
                        "route": answer.route,
                        "status": answer.status,
                        "tools": [t["name"] for t in answer.tools],
                        "calls_used": used,
                    }
                )
            )
    rewrite = QueryRewriter(settings, allow_api=True).rewrite(
        "Mon argent n'est toujours pas revenu, combien de temps dois-je attendre ?", enabled=True
    )
    report = {
        "scope": "live_smoke_demonstrations_not_scientific_benchmark",
        "backend": "qdrant_local_persistent_not_server",
        "answers": results,
        "rewriting": rewrite.model_dump(),
        "authorized_api_calls": 20,
        "used_api_calls": used,
    }
    (ROOT / "live_agent_check.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({"rewriting": rewrite.status, "calls_used": used}))


if __name__ == "__main__":
    asyncio.run(main())
