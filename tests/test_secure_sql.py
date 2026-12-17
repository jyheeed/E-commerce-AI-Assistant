"""Functional SQL defenses and reference analytics on a synthetic miniature database."""

import hashlib
import sqlite3

import pytest
from test_olist_data import raw_dataset as raw_dataset

from ecommerce_assistant.data.analytics import REFERENCE_QUERIES, run_reference_queries
from ecommerce_assistant.data.pipeline import build_database
from ecommerce_assistant.data.sql import (
    SecureSQLService,
    SQLRequest,
    SQLSafetyError,
    validate_select,
)
from ecommerce_assistant.data.text_to_sql import SQLDraft, answer_sql


@pytest.fixture
def sql_database(raw_dataset, tmp_path):
    raw, _ = raw_dataset
    output = tmp_path / "database"
    build_database(raw, output)
    return output / "olist.sqlite3"


@pytest.mark.parametrize("name", list(REFERENCE_QUERIES))
def test_secure_results_match_fixed_references(sql_database, name):
    before = hashlib.sha256(sql_database.read_bytes()).hexdigest()
    result = SecureSQLService(sql_database).execute(SQLRequest(sql=REFERENCE_QUERIES[name]))
    assert [dict(zip(result.columns, row, strict=True)) for row in result.rows] == (
        run_reference_queries(sql_database)[name]
    )
    assert hashlib.sha256(sql_database.read_bytes()).hexdigest() == before


@pytest.mark.parametrize(
    "sql",
    [
        "DROP TABLE orders",
        "SELECT 1; DELETE FROM orders",
        "ATTACH DATABASE ':memory:' AS other",
        "PRAGMA writable_schema=1",
        "SELECT * FROM sqlite_master",
        "SELECT load_extension('anything')",
        "SELECT randomblob(1000000000)",
        "SELECT readfile('secret')",
        "SELECT bad_column FROM orders",
        "SELECT * FROM (SELECT bad_column FROM orders) x",
        "SELECT * FROM orders CROSS JOIN order_items",
        "WITH RECURSIVE x(a) AS (SELECT 1 UNION ALL SELECT a+1 FROM x) SELECT * FROM x",
        "SELECT * FROM pragma_table_info('orders')",
        "SELECT * FROM other.orders",
    ],
)
def test_adversarial_queries_are_rejected(sql_database, sql):
    with pytest.raises(SQLSafetyError):
        SecureSQLService(sql_database).execute(SQLRequest(sql=sql))


def test_aliases_ctes_binds_and_limits(sql_database):
    service = SecureSQLService(sql_database, max_rows=1)
    result = service.execute(
        SQLRequest(
            sql="WITH x AS (SELECT order_id FROM orders WHERE order_status=:status) "
            "SELECT order_id FROM x",
            parameters={"status": "delivered"},
        )
    )
    assert len(result.rows) == 1
    result = service.execute(SQLRequest(sql="SELECT order_id FROM orders"))
    assert result.truncated
    assert len(result.rows) == 1


def test_authorizer_independently_blocks_writes_and_metadata(sql_database):
    service = SecureSQLService(sql_database)
    with sqlite3.connect(sql_database.as_uri() + "?mode=ro", uri=True) as connection:
        connection.set_authorizer(service._authorize)
        for sql in (
            "SELECT * FROM sqlite_master",
            "PRAGMA user_version",
            "UPDATE orders SET order_status='bad'",
        ):
            with pytest.raises(sqlite3.DatabaseError):
                connection.execute(sql)


def test_vm_budget_and_llm_safety_failure_are_not_repaired(sql_database):
    with pytest.raises(SQLSafetyError, match="budget"):
        SecureSQLService(sql_database, max_vm_steps=100).execute(
            SQLRequest(sql="SELECT COUNT(*) FROM orders a JOIN orders b ON a.order_id<>b.order_id")
        )

    class UnsafeProvider:
        calls = 0

        def draft(self, question, schema, error=None):
            self.calls += 1
            return SQLDraft(sql="DROP TABLE orders")

    provider = UnsafeProvider()
    with pytest.raises(SQLSafetyError):
        answer_sql("delete all orders", SecureSQLService(sql_database), provider)
    assert provider.calls == 1


def test_fake_text_to_sql_and_unsafe_functions():
    class Provider:
        def draft(self, question, schema, error=None):
            assert "orders" in schema["tables"]
            return SQLDraft(sql="SELECT COUNT(*) AS orders FROM orders")

    assert "COUNT" in validate_select(
        Provider().draft("count orders", {"tables": {"orders": {}}}).sql
    )


def test_sqlite_strftime_generated_by_sqlglot_is_allowed(sql_database):
    result = SecureSQLService(sql_database).execute(
        SQLRequest(
            sql=(
                "SELECT COUNT(*) AS orders FROM orders "
                "WHERE strftime('%Y',order_purchase_timestamp)='2018'"
            )
        )
    )
    assert result.rows == ((2,),)
