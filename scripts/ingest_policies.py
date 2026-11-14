"""Load, chunk and synchronize the active policy snapshot without vectors or LLMs."""

import argparse
import json
from pathlib import Path

from ecommerce_assistant.config import Settings
from ecommerce_assistant.ingestion.chunking import ChunkingConfig
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks


def main() -> None:
    """Run an idempotent ingestion and show a real passage with its provenance."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--registry", type=Path)
    arguments = parser.parse_args()
    settings = Settings()
    config = ChunkingConfig(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap,
                            separators=settings.chunk_separators)
    registry = arguments.registry or settings.policies_registry
    report = ingest_corpus(load_policy_corpus(arguments.manifest or settings.policies_manifest),
                           config, registry)
    chunks = read_active_chunks(registry)
    report["registry"] = str(registry)
    report["example_chunk"] = chunks[0].model_dump(mode="json") if chunks else None
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
