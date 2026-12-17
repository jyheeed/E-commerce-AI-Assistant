"""Exercise real stdio MCP on the configured SQLite and optional existing policy index."""

import argparse
import asyncio
import json
from pathlib import Path

from ecommerce_assistant.config import Settings
from ecommerce_assistant.mcp_client import business_session


async def verify(settings: Settings, search: bool) -> dict:
    report = {"transport": "real_mcp_stdio"}
    async with business_session(settings) as client:
        schema = await client.call("explain_schema", {})
        report["schema_tables"] = len(schema["tables"])
        report["groq_forwarded"] = schema["server"]["groq_environment_present"]
        result = await client.call("run_sql", {
            "request":{"sql":"SELECT COUNT(*) AS orders FROM orders"}
        })
        report["orders"] = result["rows"][0][0]
        if search:
            report["retrieval"] = {}
            for method in ("dense","sparse","hybrid","hybrid_reranked"):
                result = await client.call("search_policies", {
                    "request":{"query":"What is the return deadline?","k":3,"method":method}
                })
                report["retrieval"][method] = {
                    "passages":len(result["hits"]), "corpus":result["corpus_snapshot"]
                }
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-path", type=Path)
    parser.add_argument("--search", action="store_true")
    args = parser.parse_args()
    settings = Settings(qdrant_local_path=args.local_path)
    report = asyncio.run(verify(settings,args.search))
    output=Path(".cache/final_validation/mcp_check.json")
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
