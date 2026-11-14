"""Real extraction, chunk provenance and transactional revision lifecycle tests."""

import json
import sqlite3
from io import BytesIO

import pytest
from pydantic import ValidationError
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from ecommerce_assistant.ingestion.chunking import ChunkingConfig, chunk_policy
from ecommerce_assistant.ingestion.extraction import extract_pages
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks


def make_pdf(pages: list[list[str]], *, encrypted: bool = False) -> bytes:
    """Build a tiny genuine text PDF with pypdf, avoiding an extra rendering library."""
    writer = PdfWriter()
    for lines in pages:
        page = writer.add_blank_page(width=600, height=800)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})
        })
        commands = ["BT /F1 10 Tf 20 700 Td"]
        for line in lines:
            escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            commands.append(f"({escaped}) Tj 0 -14 Td")
        commands.append("ET")
        stream = DecodedStreamObject()
        stream.set_data("\n".join(commands).encode("ascii"))
        page[NameObject("/Contents")] = writer._add_object(stream)
    if encrypted:
        writer.encrypt("test-password")
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def save_manifest(root, manifest):
    """Persist only the test catalogue."""
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def test_pdf_extraction_preserves_physical_page_numbers():
    pages = extract_pages(make_pdf([["First page"], [], ["Third page"]]), "pdf")
    assert [page.page_number for page in pages] == [1, 2, 3]
    assert "First page" in pages[0].text
    assert pages[1].text.strip() == ""
    assert "Third page" in pages[2].text


@pytest.mark.parametrize("payload,pattern", [
    (b"not a PDF", "Invalid PDF"),
    (make_pdf([[]]), "no extractable text"),
    (make_pdf([["Private"]], encrypted=True), "Encrypted PDF"),
])
def test_unusable_pdfs_fail_explicitly(payload, pattern):
    with pytest.raises(ValueError, match=pattern):
        extract_pages(payload, "pdf")


@pytest.mark.parametrize("suffix", ["txt", "pdf"])
def test_catalogued_text_and_pdf_load_and_chunk_with_provenance(policy_sources, suffix):
    root, manifest = policy_sources
    (root / "returns.md").rename(root / "returns.backup")
    manifest["documents"][0]["filename"] = f"returns.{suffix}"
    lines = ["DemoShop - Return Policy",
             "SYNTHETIC DEMONSTRATION POLICY - NOT AN OFFICIAL OLIST POLICY.",
             "Request within fourteen days. Refunds follow [REF-01]."]
    payload = make_pdf([lines, ["Second page: obtain authorization before returning."]]) \
        if suffix == "pdf" else "\r\n".join(lines).encode("utf-8")
    (root / f"returns.{suffix}").write_bytes(payload)
    save_manifest(root, manifest)
    document = load_policy_corpus(root / "manifest.json").documents[0]
    chunks = chunk_policy(document, ChunkingConfig(chunk_size=120, chunk_overlap=20))
    assert chunks
    assert all(chunk.metadata.section_id is None for chunk in chunks)
    assert all(chunk.metadata.document_id == "policy-returns" for chunk in chunks)
    if suffix == "pdf":
        assert {chunk.metadata.page_number for chunk in chunks} == {1, 2}
    else:
        assert all(chunk.metadata.page_number is None for chunk in chunks)
    for chunk in chunks:
        unit = next(page for page in document.pages
                    if page.page_number == chunk.metadata.page_number)
        assert unit.text[chunk.metadata.start_char:chunk.metadata.end_char] == chunk.text


def test_chunks_are_bounded_traceable_and_have_reproducible_ids(policy_sources):
    root, _ = policy_sources
    with (root / "returns.md").open("a", encoding="utf-8") as stream:
        stream.write("\n" + "An authorization is required before shipping the item. " * 50)
    document = load_policy_corpus(root / "manifest.json").documents[0]
    config = ChunkingConfig(chunk_size=160, chunk_overlap=30)
    chunks = chunk_policy(document, config)
    repeated = chunk_policy(document, config)
    assert len(chunks) > 10
    assert chunks == repeated
    assert len({chunk.metadata.chunk_id for chunk in chunks}) == len(chunks)
    for chunk in chunks:
        assert len(chunk.text) <= 160
        section = next(s for s in document.sections if s.section_id == chunk.metadata.section_id)
        assert section.text[chunk.metadata.start_char:chunk.metadata.end_char] == chunk.text
        assert section.start_line <= chunk.metadata.start_line <= chunk.metadata.end_line
        assert chunk.metadata.end_line <= section.end_line
    changed = chunk_policy(document, ChunkingConfig(chunk_size=200, chunk_overlap=30))
    assert {c.metadata.chunk_id for c in chunks}.isdisjoint(c.metadata.chunk_id for c in changed)


@pytest.mark.parametrize("config", [
    {"chunk_size": 0}, {"chunk_size": 100, "chunk_overlap": 100},
    {"separators": ["\n\n"]},
])
def test_invalid_chunking_config_is_rejected(config):
    with pytest.raises(ValidationError):
        ChunkingConfig(**config)


def test_registry_reuses_unchanged_chunks_and_ingestion_dates(policy_sources, tmp_path):
    root, _ = policy_sources
    corpus = load_policy_corpus(root / "manifest.json")
    registry = tmp_path / "registry.sqlite3"
    config = ChunkingConfig()
    initial = ingest_corpus(corpus, config, registry)
    chunks = read_active_chunks(registry)
    assert set(initial["documents"].values()) == {"created"}
    assert all(chunk.metadata.ingestion_date is not None for chunk in chunks)
    second = ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    assert set(second["documents"].values()) == {"unchanged"}
    assert second["retired_chunk_ids"] == []
    assert read_active_chunks(registry) == chunks


def test_updates_archive_old_passages_and_reject_downgrades(policy_sources, tmp_path):
    root, manifest = policy_sources
    registry = tmp_path / "registry.sqlite3"
    config = ChunkingConfig()
    ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    old_chunks = read_active_chunks(registry)
    with (root / "returns.md").open("a", encoding="utf-8") as stream:
        stream.write("\nA changed rule needs a new version.\n")
    with pytest.raises(ValueError, match="without version bump"):
        ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    assert read_active_chunks(registry) == old_chunks
    manifest["documents"][0]["version"] = "1.1.0"
    save_manifest(root, manifest)
    result = ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    assert result["documents"]["policy-returns"] == "new_version"
    assert result["retired_chunk_ids"]
    active = read_active_chunks(registry)
    assert all(c.metadata.version == "1.1.0" for c in active
               if c.metadata.document_id == "policy-returns")
    with sqlite3.connect(registry) as connection:
        assert connection.execute("SELECT COUNT(*) FROM revisions").fetchone()[0] == 3
    manifest["documents"][0]["version"] = "1.0.0"
    save_manifest(root, manifest)
    with pytest.raises(ValueError, match="downgrade"):
        ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    assert read_active_chunks(registry) == active


def test_rechunking_changes_active_ids_without_changing_policy_version(policy_sources, tmp_path):
    root, _ = policy_sources
    corpus = load_policy_corpus(root / "manifest.json")
    registry = tmp_path / "registry.sqlite3"
    ingest_corpus(corpus, ChunkingConfig(), registry)
    result = ingest_corpus(corpus, ChunkingConfig(chunk_size=100, chunk_overlap=20), registry)
    assert set(result["documents"].values()) == {"rechunked"}
    assert result["retired_chunk_ids"]
    assert all(c.metadata.version == "1.0.0" for c in read_active_chunks(registry))


def test_full_snapshot_removes_only_active_references(policy_sources, tmp_path):
    root, manifest = policy_sources
    registry = tmp_path / "registry.sqlite3"
    config = ChunkingConfig()
    ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    manifest["documents"] = manifest["documents"][1:]
    (root / "returns.md").rename(root / "returns.backup")
    save_manifest(root, manifest)
    result = ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    assert result["removed_documents"] == ["policy-returns"]
    assert all(c.metadata.document_id == "policy-refunds" for c in read_active_chunks(registry))
    with sqlite3.connect(registry) as connection:
        assert connection.execute("SELECT COUNT(*) FROM revisions").fetchone()[0] == 2


def test_registry_refuses_unrelated_database_without_modifying_it(policy_sources, tmp_path):
    root, _ = policy_sources
    database = tmp_path / "other.sqlite3"
    with sqlite3.connect(database) as connection:
        connection.execute("CREATE TABLE precious_data (value TEXT)")
    before = database.read_bytes()
    with pytest.raises(ValueError, match="Not a supported"):
        ingest_corpus(load_policy_corpus(root / "manifest.json"), ChunkingConfig(), database)
    assert database.read_bytes() == before


def test_failed_snapshot_rolls_back_earlier_document_updates(policy_sources, tmp_path):
    root, manifest = policy_sources
    registry = tmp_path / "registry.sqlite3"
    config = ChunkingConfig()
    ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    before = read_active_chunks(registry)
    # The first update is valid, but the second is not. Neither must be committed.
    manifest["documents"][0]["version"] = "1.1.0"
    save_manifest(root, manifest)
    with (root / "refunds.md").open("a", encoding="utf-8") as stream:
        stream.write("\nChanged refund text without changing its declared version.\n")
    with pytest.raises(ValueError, match="without version bump"):
        ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    assert read_active_chunks(registry) == before
    with sqlite3.connect(registry) as connection:
        assert connection.execute("SELECT COUNT(*) FROM revisions").fetchone()[0] == 2


def test_historical_content_cannot_be_duplicated_under_a_new_identity(policy_sources, tmp_path):
    root, manifest = policy_sources
    registry = tmp_path / "registry.sqlite3"
    config = ChunkingConfig()
    ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    before = read_active_chunks(registry)
    manifest["documents"][0]["document_id"] = "policy-copy"
    save_manifest(root, manifest)
    with pytest.raises(ValueError, match="another identity"):
        ingest_corpus(load_policy_corpus(root / "manifest.json"), config, registry)
    assert read_active_chunks(registry) == before
