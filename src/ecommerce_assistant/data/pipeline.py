"""Strict, streaming CSV import and quality audit without changing raw files."""

import csv
import hashlib
import json
import math
import platform
import sqlite3
from collections.abc import Iterator
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from ecommerce_assistant.data.schema import TABLES, TableSpec, create_schema


def file_hash(path: Path) -> str:
    """Compute a streaming SHA-256 fingerprint of the original bytes."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def csv_records(path: Path, spec: TableSpec) -> Iterator[dict[str, str]]:
    """Validate headers and row width, including quoted multiline review fields."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(spec.columns):
            raise ValueError(f"Unexpected CSV header in {path.name}")
        for number, row in enumerate(reader, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV record {number} in {path.name}")
            yield row


def convert_row(row: dict[str, str], spec: TableSpec) -> tuple:
    """Keep text unchanged; map empty fields to NULL and validate numerical values."""
    values = []
    for column in spec.columns:
        value = row[column]
        if value == "":
            values.append(None)
            continue
        if column in spec.integers:
            numeric = Decimal(value)
            if not numeric.is_finite() or numeric != numeric.to_integral_value():
                raise ValueError(f"Non-integral value in {column}")
            values.append(int(numeric))
        elif column in spec.reals:
            numeric = float(value)
            if not math.isfinite(numeric):
                raise ValueError(f"Non-finite value in {column}")
            values.append(numeric)
        else:
            if column in spec.dates:
                parsed = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
                if parsed.strftime("%Y-%m-%d %H:%M:%S") != value:
                    raise ValueError(f"Non-canonical timestamp in {column}")
            values.append(value)
    for column in spec.money:
        amount = Decimal(row[column]) * 100
        if not amount.is_finite() or amount != amount.to_integral_value():
            raise ValueError(f"Invalid centavo precision in {column}")
        values.append(int(amount))
    return tuple(values)


def _import_table(connection: sqlite3.Connection, raw_dir: Path, table: str) -> dict:
    spec = TABLES[table]
    path = raw_dir / spec.filename
    before = file_hash(path)
    columns = list(spec.columns) + [f"{column}_cents" for column in spec.money]
    if not spec.primary_key:
        columns.insert(0, "source_row_number")
    names = ", ".join(f'"{column}"' for column in columns)
    sql = f'INSERT INTO "{table}" ({names}) VALUES ({", ".join("?" for _ in columns)})'
    missing = dict.fromkeys(spec.columns, 0)
    batch = []
    count = 0
    for count, row in enumerate(csv_records(path, spec), start=1):
        for column in spec.columns:
            missing[column] += row[column] == ""
        try:
            values = convert_row(row, spec)
        except (ValueError, InvalidOperation, OverflowError) as error:
            # Do not expose raw review/customer content in error messages.
            raise ValueError(f"Invalid value in {path.name}, record {count}") from error
        batch.append(values if spec.primary_key else (count + 1, *values))
        if len(batch) == 2000:
            connection.executemany(sql, batch)
            batch.clear()
    if batch:
        connection.executemany(sql, batch)
    if count == 0:
        raise ValueError(f"Empty input table: {path.name}")
    if file_hash(path) != before:
        raise ValueError(f"Source changed during import: {path.name}")
    group = ", ".join(f'"{column}"' for column in spec.columns)
    duplicate_rows = connection.execute(
        f'SELECT COALESCE(SUM(n - 1), 0) FROM '
        f'(SELECT COUNT(*) AS n FROM "{table}" GROUP BY {group} HAVING COUNT(*) > 1)'
    ).fetchone()[0]
    return {
        "filename": spec.filename, "sha256": before, "bytes": path.stat().st_size,
        "rows": count, "missing": missing, "duplicate_rows": duplicate_rows,
        "primary_key": list(spec.primary_key),
        "columns": [dict(zip(("name", "type", "not_null", "default", "primary_key"), info[1:]))
                    for info in connection.execute(f'PRAGMA table_info("{table}")')],
    }


def _diagnostics(connection: sqlite3.Connection) -> dict:
    checks = {
        "products_without_translation": """
            SELECT COUNT(*) FROM products p LEFT JOIN category_translation t
            ON p.product_category_name=t.product_category_name
            WHERE p.product_category_name IS NOT NULL AND t.product_category_name IS NULL""",
        "orders_without_items": """SELECT COUNT(*) FROM orders o WHERE NOT EXISTS
            (SELECT 1 FROM order_items i WHERE i.order_id=o.order_id)""",
        "orders_without_payments": """SELECT COUNT(*) FROM orders o WHERE NOT EXISTS
            (SELECT 1 FROM order_payments p WHERE p.order_id=o.order_id)""",
        "orders_without_reviews": """SELECT COUNT(*) FROM orders o WHERE NOT EXISTS
            (SELECT 1 FROM order_reviews r WHERE r.order_id=o.order_id)""",
        "repeated_review_ids": """SELECT COALESCE(SUM(n-1),0) FROM
            (SELECT COUNT(*) n FROM order_reviews GROUP BY review_id HAVING COUNT(*)>1)""",
        "repeated_geolocation_zip_rows": """SELECT COALESCE(SUM(n-1),0) FROM
            (SELECT COUNT(*) n FROM geolocation GROUP BY geolocation_zip_code_prefix
            HAVING COUNT(*)>1)""",
        "delivery_before_purchase": """SELECT COUNT(*) FROM orders
            WHERE order_delivered_customer_date < order_purchase_timestamp""",
        "delivered_without_delivery_timestamp": """SELECT COUNT(*) FROM orders
            WHERE order_status='delivered' AND order_delivered_customer_date IS NULL""",
        "negative_price_or_freight": """SELECT COUNT(*) FROM order_items
            WHERE price_cents < 0 OR freight_value_cents < 0""",
        "negative_payment": "SELECT COUNT(*) FROM order_payments WHERE payment_value_cents < 0",
        "invalid_review_score": """SELECT COUNT(*) FROM order_reviews
            WHERE review_score IS NULL OR review_score NOT BETWEEN 1 AND 5""",
    }
    return {name: connection.execute(sql).fetchone()[0] for name, sql in checks.items()}


def build_database(raw_dir: Path, output_dir: Path) -> dict:
    """Import all sources into a new run directory; never overwrite an existing run.

    Failed runs retain a `.building` database for diagnosis, never a published database.
    Callers can retry using a different output directory after investigating the failure.
    """
    raw_dir = Path(raw_dir).resolve()
    output_dir = Path(output_dir).resolve()
    missing = [spec.filename for spec in TABLES.values() if not (raw_dir / spec.filename).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required CSV files: {', '.join(missing)}")
    if output_dir == raw_dir or raw_dir in output_dir.parents:
        raise ValueError("Output directory must be outside the raw input directory")
    output_dir.mkdir(parents=True, exist_ok=False)
    staging = output_dir / "olist.building.sqlite3"
    report = {
        "format_version": 1,
        "created_at": datetime.now(UTC).isoformat(),
        "python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
        "dataset": "Olist historical CSV; no synthetic policy data",
        "tables": {},
    }
    connection = sqlite3.connect(staging)
    try:
        create_schema(connection)
        for table in TABLES:
            try:
                report["tables"][table] = _import_table(connection, raw_dir, table)
            except sqlite3.IntegrityError as error:
                raise sqlite3.IntegrityError(f"Relational validation failed in {table}") from error
        violations = connection.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise ValueError("Foreign key violations; database will not be published")
        report["foreign_key_violations"] = len(violations)
        report["integrity_check"] = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if report["integrity_check"] != "ok":
            raise ValueError("Database integrity check failed")
        report["diagnostics"] = _diagnostics(connection)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    # Check every source again to catch changes after an individual table's import.
    for info in report["tables"].values():
        if file_hash(raw_dir / info["filename"]) != info["sha256"]:
            raise ValueError("A raw source changed before database publication")
    (output_dir / "quality_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    staging.rename(output_dir / "olist.sqlite3")
    return report
