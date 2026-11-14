"""Named reference analytics with read-only SQLite and independent CSV calculations.

This is not the future arbitrary SQL/MCP tool: only fixed queries are executed.
All monetary totals are integer BRL centavos; all order statuses are included
unless the query explicitly filters delivered orders.
"""

import csv
import math
import sqlite3
from collections import Counter, defaultdict
from collections.abc import Iterator
from datetime import datetime
from decimal import Decimal
from pathlib import Path

REFERENCE_QUERIES = {
    "orders_by_year": """SELECT substr(order_purchase_timestamp,1,4) AS year,
        COUNT(*) AS orders FROM orders GROUP BY year ORDER BY year""",
    "orders_by_status": """SELECT order_status, COUNT(*) AS orders FROM orders
        GROUP BY order_status ORDER BY order_status""",
    "item_totals": """SELECT COUNT(*) AS items, SUM(price_cents) AS merchandise_cents,
        SUM(freight_value_cents) AS freight_cents FROM order_items""",
    "payments_by_type": """SELECT payment_type, COUNT(*) AS payment_records,
        SUM(payment_value_cents) AS paid_cents FROM order_payments
        GROUP BY payment_type ORDER BY payment_type""",
    "top_categories": """SELECT COALESCE(p.product_category_name,'__missing__') AS category,
        t.product_category_name_english AS category_english, COUNT(*) AS items,
        SUM(i.price_cents) AS merchandise_cents FROM order_items i
        JOIN products p ON i.product_id=p.product_id
        LEFT JOIN category_translation t ON p.product_category_name=t.product_category_name
        GROUP BY p.product_category_name,t.product_category_name_english
        ORDER BY items DESC, category ASC LIMIT 10""",
    "delivery_summary": """SELECT COUNT(*) AS eligible_delivered_orders,
        AVG(julianday(order_delivered_customer_date)-julianday(order_purchase_timestamp))
            AS average_delivery_days,
        SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
            THEN 1 ELSE 0 END) AS late_orders
        FROM orders WHERE order_status='delivered'
        AND order_purchase_timestamp IS NOT NULL
        AND order_delivered_customer_date IS NOT NULL
        AND order_estimated_delivery_date IS NOT NULL""",
}


def run_reference_queries(database: Path) -> dict[str, list[dict]]:
    """Execute only predefined analytical queries on an existing read-only database."""
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA query_only = ON")
        return {name: [dict(row) for row in connection.execute(sql)]
                for name, sql in REFERENCE_QUERIES.items()}
    finally:
        connection.close()


def _records(raw_dir: Path, filename: str) -> Iterator[dict[str, str]]:
    """Read raw CSV independently of the database import/conversion implementation."""
    with (raw_dir / filename).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def calculate_csv_reference(raw_dir: Path) -> dict[str, list[dict]]:
    """Compute the same business metrics directly from raw CSV using Decimal."""
    years = Counter()
    statuses = Counter()
    delivered_days = []
    late = 0
    for order in _records(raw_dir, "olist_orders_dataset.csv"):
        years[order["order_purchase_timestamp"][:4] or None] += 1
        statuses[order["order_status"] or None] += 1
        if order["order_status"] == "delivered" and all(order[column] for column in (
            "order_purchase_timestamp", "order_delivered_customer_date",
            "order_estimated_delivery_date",
        )):
            actual = datetime.fromisoformat(order["order_delivered_customer_date"])
            purchase = datetime.fromisoformat(order["order_purchase_timestamp"])
            estimate = datetime.fromisoformat(order["order_estimated_delivery_date"])
            delivered_days.append((actual - purchase).total_seconds() / 86400)
            late += actual > estimate
    products = {row["product_id"]: row["product_category_name"] or "__missing__"
                for row in _records(raw_dir, "olist_products_dataset.csv")}
    translations = {row["product_category_name"]: row["product_category_name_english"] or None
                    for row in _records(raw_dir, "product_category_name_translation.csv")}
    category_counts = Counter()
    category_sales = defaultdict(Decimal)
    items = 0
    merchandise = Decimal(0)
    freight = Decimal(0)
    for item in _records(raw_dir, "olist_order_items_dataset.csv"):
        price = Decimal(item["price"])
        merchandise += price
        freight += Decimal(item["freight_value"])
        items += 1
        category = products[item["product_id"]]
        category_counts[category] += 1
        category_sales[category] += price
    payments = {}
    for payment in _records(raw_dir, "olist_order_payments_dataset.csv"):
        kind = payment["payment_type"] or None
        count, total = payments.get(kind, (0, Decimal(0)))
        payments[kind] = count + 1, total + Decimal(payment["payment_value"])
    return {
        "orders_by_year": [{"year": year, "orders": count}
                           for year, count in sorted(years.items(), key=lambda p: p[0] or "")],
        "orders_by_status": [{"order_status": status, "orders": count}
                             for status, count in sorted(
                                 statuses.items(), key=lambda p: p[0] or ""
                             )],
        "item_totals": [{"items": items, "merchandise_cents": int(merchandise * 100),
                         "freight_cents": int(freight * 100)}],
        "payments_by_type": [{"payment_type": kind, "payment_records": count,
                              "paid_cents": int(total * 100)}
                             for kind, (count, total) in sorted(
                                 payments.items(), key=lambda p: p[0] or ""
                             )],
        "top_categories": [{"category": category,
                            "category_english": translations.get(category),
                            "items": category_counts[category],
                            "merchandise_cents": int(category_sales[category] * 100)}
                           for category in sorted(category_counts,
                                                  key=lambda c: (-category_counts[c], c))[:10]],
        "delivery_summary": [{"eligible_delivered_orders": len(delivered_days),
                              "average_delivery_days": (sum(delivered_days) / len(delivered_days)
                                                        if delivered_days else None),
                              "late_orders": late if delivered_days else None}],
    }


def compare_results(actual: dict, expected: dict) -> dict[str, bool]:
    """Compare every row and field; only delivery-day arithmetic allows 1e-7 day error."""
    matches = {}
    for name in expected.keys() | actual.keys():
        left, right = actual.get(name), expected.get(name)
        valid = left is not None and right is not None and len(left) == len(right)
        if valid:
            for a, b in zip(left, right, strict=True):
                if a.keys() != b.keys():
                    valid = False
                    break
                for column, value in b.items():
                    observed = a[column]
                    if column == "average_delivery_days" and value is not None:
                        valid &= observed is not None and math.isclose(
                            observed, value, rel_tol=0, abs_tol=1e-7
                        )
                    else:
                        valid &= observed == value
        matches[name] = bool(valid)
    return matches
