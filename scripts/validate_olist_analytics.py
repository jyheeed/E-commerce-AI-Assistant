"""Compare fixed SQL analytics with independent calculations on unchanged CSVs."""

import argparse
import json
from pathlib import Path

from ecommerce_assistant.data.analytics import (
    REFERENCE_QUERIES,
    calculate_csv_reference,
    compare_results,
    run_reference_queries,
)
from ecommerce_assistant.data.pipeline import file_hash


def main() -> int:
    """Require matching source hashes and write a new validation report exclusively."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/olist"))
    parser.add_argument("--run-dir", type=Path, default=Path("data/processed/olist"))
    arguments = parser.parse_args()
    quality = json.loads((arguments.run_dir / "quality_report.json").read_text(encoding="utf-8"))
    for table in quality["tables"].values():
        if file_hash(arguments.raw_dir / table["filename"]) != table["sha256"]:
            raise ValueError("Raw input differs from the imported dataset")
    database = arguments.run_dir / "olist.sqlite3"
    before = file_hash(database)
    actual = run_reference_queries(database)
    reference = calculate_csv_reference(arguments.raw_dir)
    matches = compare_results(actual, reference)
    for table in quality["tables"].values():
        if file_hash(arguments.raw_dir / table["filename"]) != table["sha256"]:
            raise ValueError("Raw input changed during reference calculations")
    if file_hash(database) != before:
        raise ValueError("Database changed during validation")
    report = {
        "database_sha256": before,
        "source_sha256": {name: table["sha256"] for name, table in quality["tables"].items()},
        "queries": REFERENCE_QUERIES, "sql_results": actual, "csv_reference": reference,
        "matches": matches, "all_passed": all(matches.values()),
        "money_unit": "BRL centavos", "delivery_tolerance_days": 1e-7,
    }
    with (arguments.run_dir / "analytics_validation.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    print(json.dumps({"matches": matches, "all_passed": report["all_passed"]}, indent=2))
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
