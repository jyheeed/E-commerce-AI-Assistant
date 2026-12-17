"""Real MCP subprocess sessions over stdio, independent of Docker or models."""

import asyncio

import pytest
from test_olist_data import raw_dataset as raw_dataset
from test_secure_sql import sql_database as sql_database

from ecommerce_assistant.config import Settings
from ecommerce_assistant.mcp_client import MCPToolError, business_session, child_environment


def test_initialize_discovery_sql_and_secret_boundary(sql_database, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "never-forward-this-test-secret")
    settings = Settings(_env_file=None, sqlite_path=sql_database)
    assert "GROQ_API_KEY" not in child_environment(settings)

    async def scenario():
        async with business_session(settings) as client:
            schema = await client.call("explain_schema", {})
            assert "orders" in schema["tables"]
            assert schema["server"]["groq_environment_present"] is False
            result = await client.call(
                "run_sql", {"request": {"sql": "SELECT COUNT(*) AS orders FROM orders"}}
            )
            assert result["rows"] == [[2]]
            with pytest.raises(ValueError):
                await client.call("arbitrary_shell", {"command": "whoami"})
            with pytest.raises(ValueError):
                await client.call("run_sql", {"request": {"sql": "SELECT 1", "path": "other"}})
            with pytest.raises(MCPToolError, match="sql_rejected"):
                await client.call("run_sql", {"request": {"sql": "DROP TABLE orders"}})

    asyncio.run(scenario())
