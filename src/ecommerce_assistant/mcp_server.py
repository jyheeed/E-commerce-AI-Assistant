"""Official SDK MCP stdio server; no Groq credential or .env loading in this process."""

import asyncio
import atexit
import contextlib
import os
import sys
from functools import lru_cache

from mcp.server.fastmcp import FastMCP

from ecommerce_assistant.config import Settings
from ecommerce_assistant.data.business import explain_business_schema
from ecommerce_assistant.data.sql import SecureSQLService, SQLRequest, SQLSafetyError
from ecommerce_assistant.mcp_contracts import PolicyToolRequest, ToolEnvelope
from ecommerce_assistant.retrieval.dense import PolicySearchRequest
from ecommerce_assistant.services import qdrant_client, retrieval_service


def server_settings() -> Settings:
    """Explicit .env exclusion and absent key protect the child credential boundary."""
    return Settings(_env_file=None, groq_api_key=None)


def build_server(settings: Settings) -> FastMCP:
    """Register the three business tools and retain all security checks below MCP."""
    server = FastMCP("Olist-DemoShop Assistant", log_level="WARNING")
    sql_service = SecureSQLService(
        settings.sqlite_path,
        max_rows=settings.sql_max_rows,
        timeout_seconds=settings.sql_timeout_seconds,
    )

    @lru_cache(maxsize=1)
    def policies():
        with contextlib.redirect_stdout(sys.stderr):
            client = qdrant_client(settings)
            atexit.register(client.close)
            return retrieval_service(settings, client)

    @server.tool()
    def explain_schema() -> dict:
        """Return the allowlisted historical Olist schema, units and join cautions."""
        data = explain_business_schema()
        data["server"] = {
            "transport": "MCP stdio",
            "groq_environment_present": bool(os.environ.get("GROQ_API_KEY")),
            "backend": "local_persistent_demo" if settings.qdrant_local_path else "qdrant_server",
        }
        return ToolEnvelope(status="ok", data=data).model_dump(mode="json")

    @server.tool()
    def run_sql(request: SQLRequest) -> dict:
        """Execute only a parsed read-only analytical SELECT with strict resource limits."""
        try:
            result = sql_service.execute(request)
            return ToolEnvelope(status="ok", data=result.model_dump(mode="json")).model_dump()
        except SQLSafetyError as error:
            code = (
                "sql_recoverable"
                if str(error) == "SQL execution rejected or failed"
                else "sql_rejected"
            )
            return ToolEnvelope(status="error", error_code=code).model_dump()

    @server.tool()
    async def search_policies(request: PolicyToolRequest) -> dict:
        """Retrieve canonical synthetic DemoShop evidence without generating an answer."""
        try:
            print("MCP search start: " + request.method, file=sys.stderr, flush=True)
            query = PolicySearchRequest.model_validate(request.model_dump(exclude={"method"}))

            def search():
                with contextlib.redirect_stdout(sys.stderr):
                    print("MCP retrieval factory", file=sys.stderr, flush=True)
                    service = policies()
                    print("MCP retrieval ready", file=sys.stderr, flush=True)
                    return service.search(
                        settings.policies_registry, query, method=request.method, rewrite=False
                    )

            result = await asyncio.to_thread(search)
            print("MCP search completed", file=sys.stderr, flush=True)
            return ToolEnvelope(status="ok", data=result.model_dump(mode="json")).model_dump()
        except Exception:
            return ToolEnvelope(status="error", error_code="retrieval_unavailable").model_dump()

    return server


def main() -> None:
    # Initialize numerical DLLs on the main Windows thread, without loading any model.
    try:
        import scipy.linalg  # noqa: F401
    except ImportError:
        pass
    build_server(server_settings()).run(transport="stdio")


if __name__ == "__main__":
    main()
