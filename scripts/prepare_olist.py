"""Build a new Olist database and emit a machine-readable quality report."""

import argparse
import json
from pathlib import Path

from ecommerce_assistant.data.pipeline import build_database


def main() -> None:
    """Prepare immutable input CSVs without downloading data or replacing outputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/olist"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/olist"))
    arguments = parser.parse_args()
    report = build_database(arguments.raw_dir, arguments.output_dir)
    print(json.dumps({
        "database": str(arguments.output_dir / "olist.sqlite3"),
        "rows": {name: table["rows"] for name, table in report["tables"].items()},
        "diagnostics": report["diagnostics"],
        "integrity_check": report["integrity_check"],
    }, indent=2))


if __name__ == "__main__":
    main()
