"""Source validation, stable provenance and cross-document reference checks."""

import hashlib
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from ecommerce_assistant.ingestion.policies import (
    SYNTHETIC_NOTICE,
    corpus_summary,
    load_policy_corpus,
)


def test_source_hashes_sections_and_line_provenance(policy_sources):
    root, _ = policy_sources
    before = {path.name: path.read_bytes() for path in root.iterdir()}
    corpus = load_policy_corpus(root / "manifest.json")
    assert before == {path.name: path.read_bytes() for path in root.iterdir()}
    document = corpus.documents[0]
    assert document.file_hash == hashlib.sha256(before["returns.md"]).hexdigest()
    assert document.descriptor.document_id == "policy-returns"
    assert document.source == "policies/returns.md"
    section = document.sections[0]
    source_lines = document.text.splitlines()
    assert section.start_line == 5
    assert section.end_line == 7
    assert "\n".join(source_lines[section.start_line - 1:section.end_line]) == section.text
    summary = corpus_summary(corpus)
    assert summary["documents_count"] == 2
    assert summary["sections_count"] == 2
    assert corpus.loaded_at.utcoffset().total_seconds() == 0
    assert "text" not in summary["documents"][0]


def test_windows_line_endings_keep_byte_hash_and_valid_citations(policy_sources):
    root, _ = policy_sources
    path = root / "returns.md"
    raw = path.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8")
    path.write_bytes(raw)
    document = load_policy_corpus(root / "manifest.json").documents[0]
    assert document.file_hash == hashlib.sha256(raw).hexdigest()
    assert document.sections[0].start_line == 5
    assert document.sections[0].end_line == 7
    assert "\r" not in document.text


@pytest.mark.parametrize("field,value", [
    ("filename", "../returns.md"),
    ("filename", "C:\\returns.md"),
    ("filename", "returns.docx"),
    ("version", "latest"),
    ("effective_date", "2026-02-30"),
    ("category", "unknown"),
])
def test_invalid_catalogue_metadata_is_rejected(policy_sources, field, value):
    root, manifest = policy_sources
    manifest["documents"][0][field] = value
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValidationError):
        load_policy_corpus(root / "manifest.json")


@pytest.mark.parametrize("field", ["document_id", "filename"])
def test_ambiguous_catalogue_identity_is_rejected(policy_sources, field):
    root, manifest = policy_sources
    manifest["documents"][1][field] = manifest["documents"][0][field]
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValidationError, match="Duplicate"):
        load_policy_corpus(root / "manifest.json")


@pytest.mark.parametrize("case,pattern", [
    ("notice", "Missing synthetic-policy notice"),
    ("reference", "Unresolved policy references"),
    ("section", "Duplicate policy section identifier"),
    ("title", "Policy title does not match"),
    ("empty_section", "Empty policy section"),
])
def test_invalid_document_content_is_rejected(policy_sources, case, pattern):
    root, _ = policy_sources
    path = root / "returns.md"
    text = path.read_text(encoding="utf-8")
    if case == "notice":
        text = text.replace(SYNTHETIC_NOTICE, "")
    elif case == "reference":
        text = text.replace("[REF-01]", "[REF-99]")
    elif case == "section":
        text += "\n## REF-01 — Repeated identifier\n\nAnother rule.\n"
    elif case == "title":
        text = text.replace("Return Policy", "Different Policy")
    else:
        text += "\n## RET-02 — Empty section\n\n"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match=pattern):
        load_policy_corpus(root / "manifest.json")


def test_exact_duplicate_content_is_rejected(policy_sources):
    root, manifest = policy_sources
    manifest["documents"][1]["document_name"] = "Return Policy"
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (root / "refunds.md").write_bytes((root / "returns.md").read_bytes())
    with pytest.raises(ValueError, match="Exact duplicate policy content"):
        load_policy_corpus(root / "manifest.json")


def test_unlisted_document_is_not_silently_ignored(policy_sources):
    root, _ = policy_sources
    (root / "unlisted.txt").write_text("An uncatalogued policy", encoding="utf-8")
    with pytest.raises(ValueError, match="Unlisted policy sources"):
        load_policy_corpus(root / "manifest.json")


def test_missing_source_is_reported(policy_sources):
    root, manifest = policy_sources
    manifest["documents"][0]["filename"] = "missing.md"
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    # Remove it from the candidate set without deleting any source.
    (root / "returns.md").rename(root / "returns.backup")
    with pytest.raises(FileNotFoundError):
        load_policy_corpus(root / "manifest.json")


def test_project_corpus_has_resolvable_sections_and_declared_sources():
    manifest = Path(__file__).resolve().parents[1] / "data/policies/manifest.json"
    corpus = load_policy_corpus(manifest)
    assert len(corpus.documents) == 8
    assert sum(len(document.sections) for document in corpus.documents) == 32
    assert all(document.synthetic for document in corpus.documents)
