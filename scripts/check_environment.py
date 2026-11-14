"""Offline smoke check; run from the repository root after installation."""

import json
import platform
import sqlite3
import sys
from importlib.metadata import version

from ecommerce_assistant import __version__
from ecommerce_assistant.config import Settings


def main() -> int:
    """Validate local prerequisites without printing configuration or credentials."""
    if not (3, 11) <= sys.version_info[:2] < (3, 14):
        print("Unsupported Python version: use Python 3.11, 3.12 or 3.13.")
        return 1
    try:
        Settings()
    except ValueError:
        print("Invalid configuration. Check .env against .env.example; values are hidden.")
        return 1
    print(json.dumps({
        "status": "ok",
        "project": __version__,
        "python": platform.python_version(),
        "sqlite": sqlite3.sqlite_version,
        "pydantic": version("pydantic"),
        "scope": "local configuration only; no external service tested",
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
