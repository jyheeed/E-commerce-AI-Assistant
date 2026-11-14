"""Shared minimal policy sources for offline ingestion tests."""

import json

import pytest

from ecommerce_assistant.ingestion.policies import SYNTHETIC_NOTICE


@pytest.fixture
def policy_sources(tmp_path):
    """Create two linked policies without models, APIs or external services."""
    root = tmp_path / "policies"
    root.mkdir()
    manifest = {
        "format_version": 1, "company": "DemoShop", "synthetic": True,
        "documents": [
            {"document_id": "policy-returns", "document_name": "Return Policy",
             "filename": "returns.md", "category": "returns", "version": "1.0.0",
             "language": "en", "effective_date": "2026-11-14"},
            {"document_id": "policy-refunds", "document_name": "Refund Policy",
             "filename": "refunds.md", "category": "refunds", "version": "1.0.0",
             "language": "en", "effective_date": "2026-11-14"},
        ],
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (root / "returns.md").write_text(
        f"# DemoShop — Return Policy\n\n{SYNTHETIC_NOTICE}\n\n"
        "## RET-01 — Requests\n\nRequest a return. Refunds follow [REF-01].\n",
        encoding="utf-8",
    )
    (root / "refunds.md").write_text(
        f"# DemoShop — Refund Policy\n\n{SYNTHETIC_NOTICE}\n\n"
        "## REF-01 — Refunds\n\nInspect the returned item before approval.\n",
        encoding="utf-8",
    )
    return root, manifest
