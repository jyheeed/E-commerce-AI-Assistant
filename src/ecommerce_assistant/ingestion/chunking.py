"""LangChain splitting with stable identities and exact source offsets."""

import hashlib
import json
from datetime import date, datetime
from importlib.metadata import version
from typing import Literal
from uuid import NAMESPACE_URL, uuid5

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, ConfigDict, Field, model_validator

from ecommerce_assistant.ingestion.policies import LoadedPolicy, PolicyCategory


class ChunkingConfig(BaseModel):
    """Character-based recursive splitting; overlap is a target, not a guarantee."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    chunk_size: int = Field(default=1000, gt=0)
    chunk_overlap: int = Field(default=150, ge=0)
    separators: tuple[str, ...] = ("\n\n", "\n", " ", "")

    @model_validator(mode="after")
    def validate_boundaries(self) -> "ChunkingConfig":
        """Require progress and a character fallback that enforces the maximum size."""
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        if not self.separators or self.separators[-1] != "":
            raise ValueError("separators must end with an empty character fallback")
        return self

    def fingerprint(self) -> str:
        """Include extraction and splitter versions in reproducible identities."""
        payload = {**self.model_dump(), "pipeline_version": 1,
                   "langchain-text-splitters": version("langchain-text-splitters"),
                   "pypdf": version("pypdf")}
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


class ChunkMetadata(BaseModel):
    """Provenance attached to every passage, independently of its eventual vector."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    document_id: str
    document_name: str
    document_type: Literal["markdown", "text", "pdf"]
    source: str
    version: str
    category: PolicyCategory
    language: str
    effective_date: date
    synthetic: Literal[True] = True
    file_hash: str
    chunk_id: str
    chunk_index: int = Field(ge=0)
    section_id: str | None
    page_number: int | None = Field(ge=1)
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    start_char: int = Field(ge=0)
    end_char: int = Field(gt=0)
    config_fingerprint: str
    ingestion_date: datetime | None = None


class PolicyChunk(BaseModel):
    """A passage plus validated provenance; never an answer or retrieval score."""

    model_config = ConfigDict(frozen=True)
    text: str = Field(min_length=1)
    metadata: ChunkMetadata


def chunk_policy(document: LoadedPolicy, config: ChunkingConfig) -> tuple[PolicyChunk, ...]:
    """Split within a Markdown section or PDF page; never mix their provenance."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size, chunk_overlap=config.chunk_overlap,
        separators=list(config.separators), add_start_index=True, strip_whitespace=False,
    )
    fingerprint = config.fingerprint()
    descriptor = document.descriptor
    units = [(s.text, s.start_line, s.section_id, None) for s in document.sections]
    if document.document_type != "markdown":
        units = [(page.text, 1, None, page.page_number) for page in document.pages]
    chunks = []
    for text, first_line, section_id, page_number in units:
        for passage in splitter.create_documents([text]):
            if not passage.page_content.strip():
                continue
            start = passage.metadata["start_index"]
            stop = start + len(passage.page_content)
            if start < 0 or text[start:stop] != passage.page_content:
                raise ValueError("Cannot map a LangChain chunk to its source")
            identity = {
                **descriptor.model_dump(mode="json"), "source": document.source,
                "file_hash": document.file_hash, "config": fingerprint,
                "section_id": section_id, "page_number": page_number,
                "start": start, "stop": stop, "index": len(chunks),
            }
            chunk_id = str(uuid5(NAMESPACE_URL, json.dumps(identity, sort_keys=True)))
            metadata = ChunkMetadata(
                document_id=descriptor.document_id, document_name=descriptor.document_name,
                document_type=document.document_type, source=document.source,
                version=descriptor.version, category=descriptor.category,
                language=descriptor.language, effective_date=descriptor.effective_date,
                file_hash=document.file_hash, chunk_id=chunk_id, chunk_index=len(chunks),
                section_id=section_id, page_number=page_number,
                start_line=first_line + text.count("\n", 0, start),
                end_line=first_line + text.count("\n", 0, stop - 1),
                start_char=start, end_char=stop, config_fingerprint=fingerprint,
            )
            chunks.append(PolicyChunk(text=passage.page_content, metadata=metadata))
    if not chunks:
        raise ValueError(f"No chunks extracted from {descriptor.document_id}")
    return tuple(chunks)
