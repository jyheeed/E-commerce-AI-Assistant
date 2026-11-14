"""Data integrity and analytics tests using explicitly synthetic miniature CSVs."""

import csv
import sqlite3
from pathlib import Path

import pytest

from ecommerce_assistant.data.analytics import (
    REFERENCE_QUERIES,
    calculate_csv_reference,
    compare_results,
    run_reference_queries,
)
from ecommerce_assistant.data.pipeline import build_database, file_hash
from ecommerce_assistant.data.schema import TABLES


def write_table(raw: Path, table: str, records: list[dict]) -> None:
    """Write fixture rows with the exact expected source headers."""
    spec = TABLES[table]
    with (raw / spec.filename).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=spec.columns)
        writer.writeheader()
        writer.writerows(records)


@pytest.fixture
def raw_dataset(tmp_path):
    """Provide all nine tables, multiple payments/items, repeated IDs and missing values."""
    raw = tmp_path / "raw"
    raw.mkdir()
    records = {}
    for name, spec in TABLES.items():
        row = dict.fromkeys(spec.columns, "example")
        row.update(dict.fromkeys(spec.integers, "1"))
        row.update(dict.fromkeys(spec.reals, "-23.5"))
        row.update(dict.fromkeys(spec.dates, "2018-01-01 00:00:00"))
        row.update(dict.fromkeys(spec.money, "10.10"))
        for column in ("order_id", "customer_id", "product_id", "seller_id"):
            if column in row:
                row[column] = column + "-1"
        for column in spec.columns:
            if "zip_code" in column:
                row[column] = "01234"
        records[name] = [row]
    order = records["orders"][0]
    order.update(order_status="delivered", order_delivered_customer_date="2018-01-03 12:00:00",
                 order_estimated_delivery_date="2018-01-03 00:00:00")
    records["orders"].append({**order, "order_id": "order-2", "order_status": "canceled",
                              "order_delivered_customer_date": ""})
    records["order_items"].append({**records["order_items"][0], "order_item_id": "2",
                                    "price": "20.20"})
    records["order_payments"][0]["payment_type"] = "credit_card"
    records["order_payments"].append({**records["order_payments"][0],
                                       "payment_sequential": "2", "payment_value": "20.20"})
    records["order_reviews"][0].update(review_comment_title="",
                                       review_comment_message='A multiline\nreview, with "quotes"')
    records["order_reviews"].append({**records["order_reviews"][0], "review_score": "2"})
    records["geolocation"].append(records["geolocation"][0].copy())
    for table, rows in records.items():
        write_table(raw, table, rows)
    return raw, records


def test_import_preserves_raw_and_legitimate_repeated_rows(raw_dataset, tmp_path):
    raw, _ = raw_dataset
    before = {path.name: file_hash(path) for path in raw.iterdir()}
    output = tmp_path / "prepared"
    report = build_database(raw, output)
    assert before == {path.name: file_hash(path) for path in raw.iterdir()}
    assert report["foreign_key_violations"] == 0
    assert report["integrity_check"] == "ok"
    assert report["tables"]["geolocation"]["rows"] == 2
    assert report["tables"]["geolocation"]["duplicate_rows"] == 1
    assert report["diagnostics"]["repeated_review_ids"] == 1
    assert report["diagnostics"]["orders_without_payments"] == 1
    assert report["tables"]["orders"]["missing"]["order_delivered_customer_date"] == 1
    connection = sqlite3.connect(output / "olist.sqlite3")
    try:
        assert connection.execute("SELECT customer_zip_code_prefix FROM customers").fetchone() == (
            "01234",
        )
        price = connection.execute("SELECT price,price_cents FROM order_items LIMIT 1").fetchone()
        assert price == (
            "10.10", 1010,
        )
        assert connection.execute("SELECT COUNT(*) FROM order_reviews").fetchone() == (2,)
    finally:
        connection.close()
    with pytest.raises(FileExistsError):
        build_database(raw, output)


def test_reference_queries_match_known_totals_without_join_inflation(raw_dataset, tmp_path):
    raw, _ = raw_dataset
    output = tmp_path / "prepared"
    build_database(raw, output)
    actual = run_reference_queries(output / "olist.sqlite3")
    reference = calculate_csv_reference(raw)
    assert all(compare_results(actual, reference).values())
    assert actual["item_totals"] == [{"items": 2, "merchandise_cents": 3030,
                                       "freight_cents": 2020}]
    assert actual["payments_by_type"] == [{"payment_type": "credit_card", "payment_records": 2,
                                            "paid_cents": 3030}]
    assert actual["delivery_summary"] == [{"eligible_delivered_orders": 1,
                                           "average_delivery_days": 2.5, "late_orders": 1}]
    altered = {**actual, "item_totals": [{**actual["item_totals"][0], "merchandise_cents": 6060}]}
    assert not compare_results(altered, reference)["item_totals"]


@pytest.mark.parametrize("table,column,value", [
    ("order_items", "price", "1.001"),
    ("products", "product_weight_g", "1.5"),
    ("orders", "order_purchase_timestamp", "2018-02-30 00:00:00"),
    ("geolocation", "geolocation_lat", "NaN"),
])
def test_invalid_typed_values_prevent_publication(raw_dataset, tmp_path, table, column, value):
    raw, records = raw_dataset
    records[table][0][column] = value
    write_table(raw, table, records[table])
    output = tmp_path / "prepared"
    with pytest.raises(ValueError, match="Invalid value"):
        build_database(raw, output)
    assert not (output / "olist.sqlite3").exists()


@pytest.mark.parametrize("case", ["duplicate_primary_key", "orphan_foreign_key", "null_key"])
def test_relational_errors_prevent_publication(raw_dataset, tmp_path, case):
    raw, records = raw_dataset
    if case == "duplicate_primary_key":
        records["customers"].append(records["customers"][0].copy())
        table = "customers"
    elif case == "orphan_foreign_key":
        records["order_items"][0]["product_id"] = "absent"
        table = "order_items"
    else:
        records["orders"][0]["customer_id"] = ""
        table = "orders"
    write_table(raw, table, records[table])
    with pytest.raises(sqlite3.IntegrityError):
        build_database(raw, tmp_path / "prepared")
    assert not (tmp_path / "prepared" / "olist.sqlite3").exists()


def test_untranslated_categories_are_reported_without_dropping_products(raw_dataset, tmp_path):
    raw, records = raw_dataset
    records["products"][0]["product_category_name"] = "untranslated"
    write_table(raw, "products", records["products"])
    report = build_database(raw, tmp_path / "prepared")
    assert report["diagnostics"]["products_without_translation"] == 1
    result = run_reference_queries(tmp_path / "prepared" / "olist.sqlite3")
    assert result["top_categories"][0]["category"] == "untranslated"
    assert result["top_categories"][0]["category_english"] is None


def test_missing_file_is_detected_before_creating_output(tmp_path):
    output = tmp_path / "prepared"
    with pytest.raises(FileNotFoundError, match="Missing required CSV"):
        build_database(tmp_path, output)
    assert not output.exists()


def test_unexpected_header_is_rejected(raw_dataset, tmp_path):
    raw, _ = raw_dataset
    (raw / TABLES["customers"].filename).write_text("unexpected\nvalue\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Unexpected CSV header"):
        build_database(raw, tmp_path / "prepared")


def test_output_inside_raw_is_rejected(raw_dataset):
    raw, _ = raw_dataset
    with pytest.raises(ValueError, match="outside the raw"):
        build_database(raw, raw / "prepared")


def test_malformed_csv_width_is_rejected(raw_dataset, tmp_path):
    raw, _ = raw_dataset
    path = raw / TABLES["customers"].filename
    with path.open("a", encoding="utf-8") as stream:
        stream.write("too,few,fields\n")
    with pytest.raises(ValueError, match="Malformed CSV record"):
        build_database(raw, tmp_path / "prepared")


def test_analytics_connection_enforces_read_only(raw_dataset, tmp_path, monkeypatch):
    raw, _ = raw_dataset
    output = tmp_path / "prepared"
    build_database(raw, output)
    database = output / "olist.sqlite3"
    before = file_hash(database)
    monkeypatch.setitem(REFERENCE_QUERIES, "accidental_write", "DELETE FROM orders")
    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        run_reference_queries(database)
    assert file_hash(database) == before


def test_analytics_does_not_create_a_missing_database(tmp_path):
    database = tmp_path / "absent.sqlite3"
    with pytest.raises(sqlite3.OperationalError):
        run_reference_queries(database)
    assert not database.exists()
