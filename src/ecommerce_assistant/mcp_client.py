"""Real official-SDK MCP initialization, discovery, typed calls and process lifetime."""

import json
import os
import sys
from contextlib import asynccontextmanager
from datetime import timedelta

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ecommerce_assistant.config import Settings
from ecommerce_assistant.data.sql import SQLResult
from ecommerce_assistant.mcp_contracts import TOOL_NAMES, ToolEnvelope, validate_arguments
from ecommerce_assistant.retrieval.dense import PolicySearchResponse


class MCPToolError(RuntimeError):
    """Safe transport/tool failure, kept separate from a business abstention."""


def child_environment(settings: Settings) -> dict[str, str]:
    """Send explicit nonsecret server settings; never pass Groq or load .env in the child."""
    allowed = {
        k: os.environ[k]
        for k in (
            "PATH",
            "SystemRoot",
            "WINDIR",
            "COMSPEC",
            "TEMP",
            "TMP",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA",
            "HOMEDRIVE",
            "HOMEPATH",
        )
        if k in os.environ
    }
    names = (
        "sqlite_path",
        "policies_registry",
        "policies_manifest",
        "qdrant_collection",
        "qdrant_url",
        "qdrant_timeout_seconds",
        "dense_model",
        "dense_model_revision",
        "dense_dimension",
        "dense_max_sequence_length",
        "model_cache",
        "embedding_device",
        "embedding_batch_size",
        "sparse_model",
        "reranker_model",
        "reranker_revision",
        "reranker_max_tokens",
        "reranker_candidates",
        "reranker_batch_size",
        "sql_max_rows",
        "sql_timeout_seconds",
        "qdrant_local_path",
    )
    from pathlib import Path

    for name in names:
        value = getattr(settings, name)
        if value is not None:
            allowed[name.upper()] = str(value.resolve() if isinstance(value, Path) else value)
    allowed["PYTHONIOENCODING"] = "utf-8"
    allowed["LANGSMITH_TRACING"] = "false"
    allowed["HF_HUB_OFFLINE"] = "1"
    allowed["OPENBLAS_NUM_THREADS"] = "1"
    allowed["OMP_NUM_THREADS"] = "1"
    allowed["MKL_NUM_THREADS"] = "1"
    allowed["TOKENIZERS_PARALLELISM"] = "false"
    return allowed


class BusinessMCPClient:
    """Only validated business arguments and results cross this boundary."""

    def __init__(self, session: ClientSession, timeout: float) -> None:
        self.session = session
        self.timeout = timeout

    async def call(self, name: str, arguments: dict) -> dict:
        validated = validate_arguments(name, arguments)
        try:
            with anyio.fail_after(self.timeout):
                result = await self.session.call_tool(name, validated)
            if result.isError:
                raise MCPToolError("MCP tool rejected the request")
            raw = result.structuredContent
            if raw is None:
                raw = json.loads(next(c.text for c in result.content if c.type == "text"))
            envelope = ToolEnvelope.model_validate(raw)
            if envelope.status == "error":
                raise MCPToolError(envelope.error_code)
            if name == "run_sql":
                return SQLResult.model_validate(envelope.data).model_dump(mode="json")
            if name == "search_policies":
                return PolicySearchResponse.model_validate(envelope.data).model_dump(mode="json")
            if not isinstance(envelope.data.get("tables"), dict):
                raise ValueError("Invalid schema result")
            return envelope.data
        except MCPToolError:
            raise
        except Exception as error:
            raise MCPToolError("MCP failure: " + type(error).__name__) from None


@asynccontextmanager
async def business_session(settings: Settings):
    """Initialize and discover tools over a real stdio child; close all contexts on exit."""
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "ecommerce_assistant.mcp_server"],
        env=child_environment(settings),
    )
    async with stdio_client(params) as streams:
        async with ClientSession(
            *streams, read_timeout_seconds=timedelta(seconds=settings.mcp_timeout_seconds)
        ) as session:
            with anyio.fail_after(settings.mcp_timeout_seconds):
                await session.initialize()
                discovered = await session.list_tools()
            if {t.name for t in discovered.tools} != TOOL_NAMES:
                raise MCPToolError("MCP tool discovery differs from the allowlist")
            yield BusinessMCPClient(session, settings.mcp_timeout_seconds)
