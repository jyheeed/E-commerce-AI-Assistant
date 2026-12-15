# Project working rules

## Scope and communication
- Explain decisions, progress and limitations in French. Use English Python names.
- Work milestone by milestone; request validation before starting the next major phase.
- Current authorized scope: phases 0–3 (user approved continuing step by step).
- Implement phase 3 in small explained milestones; phase 4 requires user validation.
- Inspect files and `git status --short` before edits. Preserve existing work.
- Never execute destructive commands without permission; never push without explicit approval.
- Propose a commit and its file list after validation; do not commit automatically.
- Never expose credentials, invent metrics, or report unexecuted checks as passing.

## Architecture
- Production code: `src/ecommerce_assistant/`, installed as a package.
- Central configuration: `config.py`, Pydantic Settings and python-dotenv.
- Target: Streamlit -> LangChain/Groq -> real MCP client -> official SDK MCP server.
- MCP tools: `run_sql`, `search_policies`, `explain_schema`.
- SQLite: read-only connections, schema allowlist, parsed SELECT validation,
  database authorizer, row limits and execution limits. A blacklist alone is insufficient.
- RAG: LangChain splitting, Sentence Transformers dense embeddings, Qdrant BM25
  via FastEmbed, Qdrant hybrid retrieval, CrossEncoder reranking.
- Historical Olist data and synthetic policies are separate sources; hybrid comparisons
  must explicitly describe a demonstration scenario.
- Add modules when implemented; avoid empty placeholder trees and monolithic UI logic.

## Quality and reproducibility
- Use type hints, docstrings, pathlib, Pydantic and modular services.
- Keep raw data immutable and excluded from Git. Do not commit model caches or local results.
- No external calls or model downloads on package import or in offline tests.
- Future server diagnostics must use stderr; MCP stdio stdout is protocol-only.
- Tests for functional changes must validate meaningful behavior; mock external APIs as needed.
- Dependencies are declared in pyproject.toml. requirements.txt installs dev, documents, vector-tests and generation.
- Heavy inference is in the retrieval extra; offline CI tests do not download models.
- Document ingestion: MD/TXT/PDF -> LangChain chunks -> a separate SQLite revision registry.
- Never use the Olist database as the ingestion registry. The full manifest is the active snapshot.
- Preserve revision history; source/metadata changes require a semantic version bump.
- Dense indexing publishes verified Qdrant snapshots behind an atomic alias.
- Reconcile all active chunks, not just the ingestion delta. Keep old collections for audit.
- Search rejects registry/index mismatches and never mixes embedding model revisions.
- Pin model revision and record dimension, token limit and inference-library versions.
- AI extra is planned; do not claim full stack compatibility until resolved and tested.
- Record measured outcomes and blockers in docs/PROGRESS.md; update plan and decisions.

## Commands (PowerShell, repository root)
```powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe scripts/check_environment.py
docker compose config --quiet
```
Use the explicit venv executable when Python is absent from PATH. If WindowsApps
or Docker access is blocked by the sandbox, request command escalation.
