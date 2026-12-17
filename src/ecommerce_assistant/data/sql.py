"""Parsed SELECT validation plus independent SQLite read-only resource defenses."""

import hashlib
import sqlite3
from pathlib import Path
from time import monotonic

import sqlglot
from pydantic import BaseModel, ConfigDict, Field
from sqlglot import exp
from sqlglot.optimizer.qualify import qualify

from ecommerce_assistant.data.business import allowed_schema

FUNCTIONS = frozenset(
    {
        "count",
        "sum",
        "avg",
        "min",
        "max",
        "coalesce",
        "ifnull",
        "nullif",
        "round",
        "abs",
        "substr",
        "substring",
        "strftime",
        "date",
        "julianday",
        "cast",
        "lower",
        "upper",
        "length",
        "case",
        "if",
        "and",
        "or",
        "time_to_str",
        "ts_or_ds_to_timestamp",
        "ts_or_ds_to_date",
    }
)


class SQLSafetyError(ValueError):
    """A fixed safe diagnostic; query text and underlying errors are never interpolated."""


class SQLRequest(BaseModel):
    """Caller can provide SELECT text and scalar binds, never a database path or pragmas."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    sql: str = Field(min_length=1, max_length=12000)
    parameters: dict[str, str | int | float | None] = Field(default_factory=dict)
    limit: int = Field(default=100, ge=1, le=1000)


class SQLResult(BaseModel):
    """Historical SQL proof, separate from documentary citations."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    status: str = "ok"
    sql: str
    parameters: dict[str, str | int | float | None]
    columns: tuple[str, ...]
    rows: tuple[tuple[str | int | float | None, ...], ...]
    truncated: bool
    elapsed_ms: float
    database_id: str
    provenance: str = "Olist historical SQLite (read-only)"
    units: dict[str, str] = Field(default_factory=dict)


def validate_select(sql: str) -> str:
    """Resolve every scope/column against the allowlisted schema before execution."""
    try:
        statements = sqlglot.parse(sql, read="sqlite")
        if len(statements) != 1 or not isinstance(statements[0], (exp.Select, exp.Union)):
            raise SQLSafetyError("Only one analytical SELECT is allowed")
        tree = statements[0]
        if len(list(tree.walk())) > 400:
            raise SQLSafetyError("Query structure exceeds the budget")
        forbidden = {
            "insert",
            "update",
            "delete",
            "drop",
            "alter",
            "create",
            "command",
            "pragma",
            "attach",
            "detach",
            "transaction",
            "commit",
            "rollback",
            "into",
            "lock",
            "copy",
            "merge",
            "intersect",
            "except",
            "window",
            "pivot",
            "lateral",
        }
        if any(n.key in forbidden for n in tree.walk()):
            raise SQLSafetyError("Unsupported SQL operation")
        for node in tree.walk():
            if isinstance(node, exp.With) and node.args.get("recursive"):
                raise SQLSafetyError("Recursive queries are disabled")
            if isinstance(node, exp.Table):
                if node.db or node.catalog or not isinstance(node.this, exp.Identifier):
                    raise SQLSafetyError("External or table-valued sources are disabled")
            if isinstance(node, exp.Join) and (
                node.args.get("kind") == "CROSS" or node.args.get("on") is None
            ):
                raise SQLSafetyError("Joins require an explicit ON condition")
            if isinstance(node, exp.Func):
                name = node.name if isinstance(node, exp.Anonymous) else node.sql_name()
                if name.lower() not in FUNCTIONS:
                    raise SQLSafetyError("Function is outside the allowlist")
            if isinstance(node, exp.Literal) and len(str(node.this)) > 256:
                raise SQLSafetyError("Literal exceeds the resource budget")
        tree = qualify(
            tree,
            dialect="sqlite",
            schema=allowed_schema(),
            validate_qualify_columns=True,
            identify=False,
        )
        # qualify resolves CTEs/aliases; physical tables must still be explicitly allowed.
        ctes = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
        for table in tree.find_all(exp.Table):
            if table.name.lower() not in allowed_schema() and table.name.lower() not in ctes:
                raise SQLSafetyError("Table is outside the allowlist")
        return tree.sql(dialect="sqlite")
    except SQLSafetyError:
        raise
    except Exception:
        raise SQLSafetyError("SQL parse, schema or column validation failed") from None


class SecureSQLService:
    """No caller-controlled path, read-only URI, authorizer and bounded SQLite VM."""

    def __init__(
        self,
        database: Path,
        *,
        max_rows: int = 100,
        timeout_seconds: float = 5,
        max_vm_steps: int = 50_000_000,
    ) -> None:
        if not 1 <= max_rows <= 1000 or timeout_seconds <= 0 or max_vm_steps < 100:
            raise ValueError("Invalid SQL execution limits")
        self.database = database.resolve()
        self.max_rows = max_rows
        self.timeout = timeout_seconds
        self.max_vm_steps = max_vm_steps

    def _authorize(self, action, first, second, database, origin) -> int:
        if action == sqlite3.SQLITE_SELECT:
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ:
            columns = allowed_schema().get((first or "").lower(), {})
            if (
                columns
                and (not second or second.lower() in columns)
                and (database == "main" or (database is None and not second))
            ):
                return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_FUNCTION and (second or "").lower() in FUNCTIONS:
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    def execute(self, request: SQLRequest) -> SQLResult:
        """Execute validated SQL; never retry a blocked query or change its safety policy."""
        canonical = validate_select(request.sql)
        if not self.database.is_file():
            raise SQLSafetyError("Olist database is unavailable")
        started = monotonic()
        cap = min(self.max_rows, request.limit)
        connection = sqlite3.connect(self.database.as_uri() + "?mode=ro", uri=True, timeout=1)
        steps = 0

        def progress() -> int:
            nonlocal steps
            steps += 100
            return int(steps >= self.max_vm_steps or monotonic() - started >= self.timeout)

        try:
            connection.execute("PRAGMA query_only=ON")
            connection.enable_load_extension(False)
            connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)
            connection.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 20000)
            connection.setlimit(sqlite3.SQLITE_LIMIT_EXPR_DEPTH, 50)
            connection.setlimit(sqlite3.SQLITE_LIMIT_COMPOUND_SELECT, 8)
            connection.setlimit(sqlite3.SQLITE_LIMIT_COLUMN, 128)
            connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, 64)
            connection.set_authorizer(self._authorize)
            connection.set_progress_handler(progress, 100)
            cursor = connection.execute(canonical, request.parameters)
            columns = tuple(item[0] for item in cursor.description)
            rows = cursor.fetchmany(cap + 1)
            stat = self.database.stat()
            identity = hashlib.sha256(
                f"{self.database.name}:{stat.st_size}:{stat.st_mtime_ns}".encode()
            ).hexdigest()
            return SQLResult(
                sql=canonical,
                parameters=request.parameters,
                columns=columns,
                rows=tuple(tuple(row) for row in rows[:cap]),
                truncated=len(rows) > cap,
                elapsed_ms=(monotonic() - started) * 1000,
                database_id=identity,
                units={
                    c: "BRL centavos"
                    if c.endswith("_cents")
                    else "calendar days"
                    if c.endswith("_days")
                    else "count/value"
                    for c in columns
                },
            )
        except sqlite3.Error as error:
            if "interrupt" in str(error).lower():
                raise SQLSafetyError("SQL resource budget exceeded") from None
            raise SQLSafetyError("SQL execution rejected or failed") from None
        finally:
            connection.close()
