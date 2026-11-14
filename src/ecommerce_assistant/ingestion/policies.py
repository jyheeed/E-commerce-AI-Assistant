"""Load MD/TXT/PDF policies and validate their source catalogue and references."""

import hashlib
import re
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ecommerce_assistant.ingestion.extraction import SourcePage, extract_pages

SYNTHETIC_NOTICE = "SYNTHETIC DEMONSTRATION POLICY — NOT AN OFFICIAL OLIST POLICY."
SECTION_PATTERN = re.compile(r"^## ([A-Z]{3}-\d{2}) — (.+)$", re.MULTILINE)
REFERENCE_PATTERN = re.compile(r"\[([A-Z]{3}-\d{2})\]")
PolicyCategory = Literal[
    "returns", "refunds", "shipping", "delivery", "cancellation", "payments", "support", "warranty"
]


class PolicyDescriptor(BaseModel):
    """Stable identity and declared version for one active policy source."""

    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

    document_id: str = Field(pattern=r"^policy-[a-z]+(?:-[a-z]+)*$")
    document_name: str = Field(min_length=1)
    filename: str = Field(pattern=r"^[a-z][a-z0-9_-]*\.(md|txt|pdf)$")
    category: PolicyCategory
    version: str = Field(pattern=r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
    language: Literal["en", "fr"]
    effective_date: date


class PolicyManifest(BaseModel):
    """Catalogue for the current synthetic corpus, not a historical-version registry."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    format_version: Literal[1]
    company: str = Field(min_length=1)
    synthetic: Literal[True]
    documents: tuple[PolicyDescriptor, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_sources(self) -> "PolicyManifest":
        """Reject ambiguous document identities or filenames on Windows and Linux."""
        identifiers = [document.document_id for document in self.documents]
        filenames = [document.filename.casefold() for document in self.documents]
        if len(identifiers) != len(set(identifiers)):
            raise ValueError("Duplicate document_id in policy manifest")
        if len(filenames) != len(set(filenames)):
            raise ValueError("Duplicate filename in policy manifest")
        return self


class PolicySection(BaseModel):
    """A citable Markdown section with its original, one-based line interval."""

    model_config = ConfigDict(frozen=True)

    section_id: str
    title: str
    text: str
    start_line: int
    end_line: int


class LoadedPolicy(BaseModel):
    """Declared metadata, normalized text, raw-byte hash and source locations."""

    model_config = ConfigDict(frozen=True)

    descriptor: PolicyDescriptor
    document_type: Literal["markdown", "text", "pdf"] = "markdown"
    synthetic: Literal[True] = True
    source: str
    file_hash: str
    text: str
    sections: tuple[PolicySection, ...]
    pages: tuple[SourcePage, ...] = ()


class PolicyCorpus(BaseModel):
    """Validated in-memory source snapshot; loading does not index or write anything."""

    model_config = ConfigDict(frozen=True)

    manifest: PolicyManifest
    loaded_at: datetime
    documents: tuple[LoadedPolicy, ...]


def _sections(text: str, filename: str) -> tuple[PolicySection, ...]:
    """Extract explicit source sections without splitting them into retrieval chunks."""
    headings = list(SECTION_PATTERN.finditer(text))
    if not headings:
        raise ValueError(f"No citable policy sections in {filename}")
    sections = []
    for position, heading in enumerate(headings):
        stop = headings[position + 1].start() if position + 1 < len(headings) else len(text)
        section_text = text[heading.start():stop].rstrip()
        if not text[heading.end():stop].strip():
            raise ValueError(f"Empty policy section in {filename}")
        start_line = text.count("\n", 0, heading.start()) + 1
        sections.append(PolicySection(
            section_id=heading.group(1), title=heading.group(2), text=section_text,
            start_line=start_line, end_line=start_line + section_text.count("\n"),
        ))
    return tuple(sections)


def load_policy_corpus(manifest_path: Path) -> PolicyCorpus:
    """Validate and load declared Markdown/TXT/PDF policies with stable provenance."""
    manifest_path = Path(manifest_path).absolute()
    root = manifest_path.parent.resolve()
    if manifest_path.resolve().parent != root:
        raise ValueError("Manifest must resolve inside its source directory")
    manifest = PolicyManifest.model_validate_json(manifest_path.read_bytes())
    declared = {document.filename for document in manifest.documents}
    unlisted = sorted(path.name for path in root.iterdir()
                      if path.suffix.lower() in {".md", ".txt", ".pdf"}
                      and path.name not in declared)
    if unlisted:
        raise ValueError(f"Unlisted policy sources: {', '.join(unlisted)}")
    documents = []
    hashes: set[str] = set()
    section_ids: set[str] = set()
    for descriptor in manifest.documents:
        source = (root / descriptor.filename).resolve()
        if source.parent != root:
            raise ValueError(f"Policy source escapes its directory: {descriptor.filename}")
        payload = source.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if digest in hashes:
            raise ValueError(f"Exact duplicate policy content: {descriptor.filename}")
        hashes.add(digest)
        document_type = {".md": "markdown", ".txt": "text", ".pdf": "pdf"}[source.suffix]
        pages = extract_pages(payload, document_type)
        text = "\n".join(page.text for page in pages)
        notice_valid = SYNTHETIC_NOTICE in text.splitlines()
        if document_type != "markdown":
            flat = " ".join(text.split())
            notice_valid = ("SYNTHETIC DEMONSTRATION POLICY" in flat
                            and "NOT AN OFFICIAL OLIST POLICY" in flat)
        if not notice_valid:
            raise ValueError(f"Missing synthetic-policy notice in {descriptor.filename}")
        title = next(line for line in text.splitlines() if line.strip()).removeprefix("# ")
        title = title.replace(" — ", " ").replace(" - ", " ")
        if title != f"{manifest.company} {descriptor.document_name}":
            raise ValueError(f"Policy title does not match manifest: {descriptor.filename}")
        sections = _sections(text, descriptor.filename) if document_type == "markdown" else ()
        for section in sections:
            if section.section_id in section_ids:
                raise ValueError(f"Duplicate policy section identifier: {section.section_id}")
            section_ids.add(section.section_id)
        documents.append(LoadedPolicy(
            descriptor=descriptor, source=f"{root.name}/{descriptor.filename}",
            file_hash=digest, text=text, sections=sections, pages=pages,
            document_type=document_type,
        ))
    for document in documents:
        unresolved = set(REFERENCE_PATTERN.findall(document.text)) - section_ids
        if unresolved:
            raise ValueError(f"Unresolved policy references in {document.descriptor.filename}: "
                             f"{', '.join(sorted(unresolved))}")
    return PolicyCorpus(manifest=manifest, loaded_at=datetime.now(UTC), documents=tuple(documents))


def corpus_summary(corpus: PolicyCorpus) -> dict:
    """Return metadata suitable for a local validation report, without duplicating text."""
    return {
        "status": "ok", "scope": "MD/TXT/PDF source validation; no vector index created",
        "company": corpus.manifest.company, "synthetic": corpus.manifest.synthetic,
        "loaded_at": corpus.loaded_at.isoformat(), "documents_count": len(corpus.documents),
        "sections_count": sum(len(document.sections) for document in corpus.documents),
        "documents": [{
            **document.descriptor.model_dump(mode="json"),
            "document_type": document.document_type, "source": document.source,
            "file_hash": document.file_hash, "characters": len(document.text),
            "pdf_page_count": len(document.pages) if document.document_type == "pdf" else None,
            "sections": [{"section_id": section.section_id, "start_line": section.start_line,
                          "end_line": section.end_line} for section in document.sections],
        } for document in corpus.documents],
    }
