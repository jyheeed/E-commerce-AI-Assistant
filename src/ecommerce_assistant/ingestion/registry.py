"""Transactional local ingestion history; distinct from Olist and future Qdrant storage."""

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from ecommerce_assistant.ingestion.chunking import ChunkingConfig, PolicyChunk, chunk_policy
from ecommerce_assistant.ingestion.policies import PolicyCorpus

APPLICATION_ID = 1162039369
SCHEMA_VERSION = 1
SCHEMA = """
CREATE TABLE IF NOT EXISTS revisions (
    revision_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    version TEXT NOT NULL,
    file_hash TEXT NOT NULL,
    descriptor_json TEXT NOT NULL,
    config_fingerprint TEXT NOT NULL,
    ingestion_date TEXT NOT NULL,
    UNIQUE(document_id, version, config_fingerprint)
);
CREATE TABLE IF NOT EXISTS chunks (
    chunk_id TEXT PRIMARY KEY,
    revision_id TEXT NOT NULL REFERENCES revisions(revision_id),
    chunk_index INTEGER NOT NULL,
    text TEXT NOT NULL,
    metadata_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS active_documents (
    document_id TEXT PRIMARY KEY,
    revision_id TEXT NOT NULL REFERENCES revisions(revision_id)
);
CREATE INDEX IF NOT EXISTS idx_revisions_document ON revisions(document_id);
CREATE INDEX IF NOT EXISTS idx_chunks_revision ON chunks(revision_id);
"""


def _validate_database(connection: sqlite3.Connection) -> None:
    """Prevent using an Olist or unrelated SQLite database as an ingestion registry."""
    app_id = connection.execute("PRAGMA application_id").fetchone()[0]
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if (app_id, version) != (APPLICATION_ID, SCHEMA_VERSION):
        raise ValueError("Not a supported policy ingestion registry")


def _active_ids(connection: sqlite3.Connection) -> set[str]:
    return {row[0] for row in connection.execute("""
        SELECT c.chunk_id FROM chunks c JOIN active_documents a
        ON c.revision_id=a.revision_id"""
    )}


def ingest_corpus(corpus: PolicyCorpus, config: ChunkingConfig, registry_path: Path) -> dict:
    """Synchronize a complete active manifest, archiving superseded chunks atomically.

    Identical sources/configurations are reused. Source/metadata changes require a
    higher semantic version. Changing chunking configuration creates a new revision
    for unchanged source content without pretending that the policy text changed.
    """
    prepared = [(document, chunk_policy(document, config)) for document in corpus.documents]
    registry_path = Path(registry_path)
    existed = registry_path.exists() and registry_path.stat().st_size > 0
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(registry_path)
    try:
        if existed:
            _validate_database(connection)
        else:
            connection.execute(f"PRAGMA application_id={APPLICATION_ID}")
            connection.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
        connection.execute("PRAGMA foreign_keys=ON")
        connection.executescript(SCHEMA)
        connection.execute("BEGIN IMMEDIATE")
        previous_ids = _active_ids(connection)
        previous_documents = {row[0] for row in connection.execute(
            "SELECT document_id FROM active_documents"
        )}
        now = datetime.now(UTC)
        statuses = {}
        for document, chunks in prepared:
            descriptor = document.descriptor
            document_id = descriptor.document_id
            metadata_json = json.dumps(descriptor.model_dump(mode="json"), sort_keys=True)
            history = connection.execute(
                "SELECT version,file_hash,descriptor_json FROM revisions WHERE document_id=?",
                (document_id,),
            ).fetchall()
            requested_version = tuple(map(int, descriptor.version.split(".")))
            if history and requested_version < max(tuple(map(int, row[0].split(".")))
                                                   for row in history):
                raise ValueError(f"Version downgrade refused for {document_id}")
            if any(row[0] == descriptor.version and
                   (row[1] != document.file_hash or row[2] != metadata_json) for row in history):
                raise ValueError(f"Source or metadata changed without version bump: {document_id}")
            duplicate = connection.execute(
                "SELECT 1 FROM revisions WHERE document_id!=? AND file_hash=? LIMIT 1",
                (document_id, document.file_hash),
            ).fetchone()
            if duplicate:
                raise ValueError(
                    f"Content already registered under another identity: {document_id}"
                )
            fingerprint = chunks[0].metadata.config_fingerprint
            revision_id = str(uuid5(NAMESPACE_URL, json.dumps({
                "descriptor": metadata_json, "hash": document.file_hash,
                "config": fingerprint, "source": document.source,
            }, sort_keys=True)))
            existing = connection.execute(
                "SELECT revision_id FROM revisions WHERE document_id=? AND version=? "
                "AND config_fingerprint=?", (document_id, descriptor.version, fingerprint),
            ).fetchone()
            if existing and existing[0] != revision_id:
                raise ValueError(f"Source location changed without version bump: {document_id}")
            if existing:
                statuses[document_id] = "unchanged"
            else:
                statuses[document_id] = ("rechunked" if any(row[0] == descriptor.version
                                                          for row in history)
                                         else "new_version" if history else "created")
                connection.execute("INSERT INTO revisions VALUES (?,?,?,?,?,?,?)", (
                    revision_id, document_id, descriptor.version, document.file_hash,
                    metadata_json, fingerprint, now.isoformat(),
                ))
                for chunk in chunks:
                    metadata = chunk.metadata.model_copy(update={"ingestion_date": now})
                    connection.execute("INSERT INTO chunks VALUES (?,?,?,?,?)", (
                        metadata.chunk_id, revision_id, metadata.chunk_index,
                        chunk.text, metadata.model_dump_json(),
                    ))
            active = connection.execute(
                "SELECT revision_id FROM active_documents WHERE document_id=?", (document_id,)
            ).fetchone()
            if not active or active[0] != revision_id:
                connection.execute("""INSERT INTO active_documents VALUES (?,?)
                    ON CONFLICT(document_id) DO UPDATE SET revision_id=excluded.revision_id""",
                                   (document_id, revision_id))
                if existing:
                    statuses[document_id] = "reactivated"
        removed = previous_documents - {document.descriptor.document_id
                                        for document in corpus.documents}
        for document_id in removed:
            connection.execute("DELETE FROM active_documents WHERE document_id=?", (document_id,))
        active_ids = _active_ids(connection)
        connection.commit()
        return {"status": "ok", "documents": statuses, "active_chunks": len(active_ids),
                "removed_documents": sorted(removed),
                "retired_chunk_ids": sorted(previous_ids - active_ids),
                "config_fingerprint": config.fingerprint(),
                "scope": "Local registry only; Qdrant has not been synchronized"}
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def read_active_chunks(registry_path: Path) -> tuple[PolicyChunk, ...]:
    """Read only active passages, with original ingestion dates, without writes."""
    uri = Path(registry_path).resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    try:
        _validate_database(connection)
        return tuple(PolicyChunk(text=text, metadata=json.loads(metadata))
                     for text, metadata in connection.execute("""
                         SELECT c.text,c.metadata_json FROM chunks c
                         JOIN active_documents a ON c.revision_id=a.revision_id
                         ORDER BY a.document_id,c.chunk_index"""))
    finally:
        connection.close()
