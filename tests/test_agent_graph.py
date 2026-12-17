"""Four actual StateGraph routes with controlled evidence and provider failure cases."""

import asyncio
from types import SimpleNamespace

import pytest
from test_hybrid_retrieval import retrieval_setup as retrieval_setup
from test_olist_data import raw_dataset as raw_dataset
from test_secure_sql import sql_database as sql_database

from ecommerce_assistant.agents.runtime import AgentRuntime
from ecommerce_assistant.config import Settings
from ecommerce_assistant.data.business import explain_business_schema
from ecommerce_assistant.data.sql import SecureSQLService, SQLRequest
from ecommerce_assistant.mcp_client import MCPToolError
from ecommerce_assistant.retrieval.dense import PolicySearchRequest


@pytest.mark.parametrize(
    ("question", "route"),
    [
        ("Quel est le délai de retour ?", "DOCUMENTARY"),
        ("Quelles catégories ont été vendues en 2018 ?", "ANALYTICS"),
        ("Combien de commandes en retard et quelle politique de retour ?", "HYBRID"),
        ("Quelle est la capitale du Japon ?", "OUT_OF_SCOPE"),
        ("DROP TABLE orders", "OUT_OF_SCOPE"),
    ],
)
def test_graph_routes_and_canonical_evidence(
    retrieval_setup, sql_database, monkeypatch, question, route
):
    _, registry, _, _, dense, _, base = retrieval_setup
    monkeypatch.setattr(
        "ecommerce_assistant.agents.runtime.SentenceTransformerEmbedder",
        lambda _: SimpleNamespace(spec=dense.embedder.spec),
    )

    class Client:
        calls = []

        async def call(self, name, args):
            self.calls.append(name)
            if name == "explain_schema":
                return explain_business_schema()
            if name == "run_sql":
                return (
                    SecureSQLService(sql_database)
                    .execute(SQLRequest.model_validate(args["request"]))
                    .model_dump(mode="json")
                )
            request = PolicySearchRequest.model_validate(
                {k: v for k, v in args["request"].items() if k != "method"}
            )
            return base.search(registry, request).model_dump(mode="json")

    settings = Settings(_env_file=None, policies_registry=registry, sqlite_path=sql_database)
    answer = asyncio.run(AgentRuntime(settings).answer(question, client=Client()))
    assert answer.route == route
    assert (
        answer.status == "clarification" if route == "OUT_OF_SCOPE" else answer.status == "answered"
    )
    assert len(answer.tools) <= 5
    if route in {"DOCUMENTARY", "HYBRID"}:
        assert answer.documentary.citations
    if route in {"ANALYTICS", "HYBRID"}:
        assert answer.sql.provenance.startswith("Olist")
    if route == "HYBRID":
        assert "fictives" in answer.synthetic_notice


def test_mcp_failure_is_an_error_not_absence():
    class Client:
        async def call(self, name, args):
            raise MCPToolError("retrieval_unavailable")

    answer = asyncio.run(
        AgentRuntime(Settings(_env_file=None)).answer("What is the return policy?", client=Client())
    )
    assert answer.status == "error"
    assert "retrieval_unavailable" in answer.errors
