"""Final local evidence collection; no API calls, model downloads or destructive changes."""

import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import urllib.request
from pathlib import Path

from ecommerce_assistant.config import Settings
from ecommerce_assistant.data.analytics import (
    REFERENCE_QUERIES,
    calculate_csv_reference,
    compare_results,
)
from ecommerce_assistant.data.sql import SecureSQLService, SQLRequest
from ecommerce_assistant.evaluation.dataset import validate_dataset


def main():
    root = Path(".cache/final_validation")
    root.mkdir(parents=True, exist_ok=True)
    report = {"scope": "local_release_validation_not_scientific_benchmark", "checks": {}}
    for name, command in (
        ("pytest", [sys.executable, "-m", "pytest", "-q"]),
        ("ruff", [sys.executable, "-m", "ruff", "check", "."]),
        ("pip_check", [sys.executable, "-m", "pip", "check"]),
        ("diff_check", ["git", "diff", "--check"]),
    ):
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300
        )
        (root / (name + "_final.txt")).write_text(result.stdout + result.stderr, encoding="utf-8")
        report["checks"][name] = {"passed": result.returncode == 0}
        if name == "pytest":
            match = re.search(r"(\d+) passed(?: in ([\d.]+)s)?", result.stdout)
            report["checks"][name].update(
                {
                    "tests": int(match[1]) if match else None,
                    "seconds": float(match[2]) if match and match[2] else None,
                }
            )
    settings = Settings()
    before = hashlib.sha256(settings.sqlite_path.read_bytes()).hexdigest()
    with sqlite3.connect(
        settings.sqlite_path.resolve().as_uri() + "?mode=ro", uri=True
    ) as connection:
        report["sqlite_integrity"] = connection.execute("PRAGMA integrity_check").fetchone()[0]
        report["foreign_key_violations"] = len(
            connection.execute("PRAGMA foreign_key_check").fetchall()
        )
    service = SecureSQLService(settings.sqlite_path)
    secure = {}
    for name, sql in REFERENCE_QUERIES.items():
        result = service.execute(SQLRequest(sql=sql))
        secure[name] = [dict(zip(result.columns, row, strict=True)) for row in result.rows]
    expected = calculate_csv_reference(Path("data/raw/olist"))
    report["independent_csv_matches"] = compare_results(secure, expected)
    report["database_unchanged"] = (
        before == hashlib.sha256(settings.sqlite_path.read_bytes()).hexdigest()
    )
    report["r09"] = validate_dataset(
        Path("evaluation/data"), settings.policies_manifest, settings.policies_registry
    ).model_dump()
    try:
        with urllib.request.urlopen("http://127.0.0.1:8501/_stcore/health", timeout=3) as health:
            report["streamlit_http_health"] = health.status
    except Exception:
        report["streamlit_http_health"] = None
    report["authorized_api_budget"] = json.loads(
        (root / "api_budget.json").read_text(encoding="utf-8")
    )
    report["mcp"] = json.loads((root / "mcp_check.json").read_text(encoding="utf-8"))
    (root / "release_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not all(check["passed"] for check in report["checks"].values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
