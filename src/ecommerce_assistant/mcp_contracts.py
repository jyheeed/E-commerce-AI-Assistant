"""Allowlisted MCP arguments and typed envelopes, with no caller-controlled paths."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from ecommerce_assistant.data.sql import SQLRequest
from ecommerce_assistant.retrieval.dense import PolicySearchRequest, RetrievalMethod

TOOL_NAMES = frozenset({"explain_schema", "run_sql", "search_policies"})


class PolicyToolRequest(PolicySearchRequest):
    """Search only; no LLM or rewriting API credentials are available in the child."""

    method: RetrievalMethod = "dense"


class ToolEnvelope(BaseModel):
    """Stable public errors never include raw server exception strings."""

    model_config = ConfigDict(extra="forbid")
    status: Literal["ok", "error"]
    data: dict | None = None
    error_code: str | None = None

    @model_validator(mode="after")
    def consistent(self):
        if self.status == "ok" and (self.data is None or self.error_code is not None):
            raise ValueError("Successful tool requires data")
        if self.status == "error" and (self.error_code is None or self.data is not None):
            raise ValueError("Tool errors require a safe code")
        return self


def validate_arguments(name: str, arguments: dict) -> dict:
    """Reject unknown tools, extra arguments and unsafe execution settings at the boundary."""
    if name not in TOOL_NAMES:
        raise ValueError("Unknown MCP tool")
    if name == "explain_schema":
        if arguments:
            raise ValueError("explain_schema accepts no arguments")
        return {}
    if set(arguments) != {"request"}:
        raise ValueError("Tool requires exactly one typed request")
    model = SQLRequest if name == "run_sql" else PolicyToolRequest
    return {"request": model.model_validate(arguments["request"]).model_dump(mode="json")}
