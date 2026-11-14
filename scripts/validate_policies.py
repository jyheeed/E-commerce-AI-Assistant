"""Validate the initial source corpus offline; do not contact Groq or Qdrant."""

import argparse
import json
from pathlib import Path

from ecommerce_assistant.config import Settings
from ecommerce_assistant.ingestion.policies import corpus_summary, load_policy_corpus


def main() -> None:
    """Print a source inventory, optionally recording it in a new JSON file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    manifest = arguments.manifest or Settings().policies_manifest
    summary = corpus_summary(load_policy_corpus(manifest))
    if arguments.output is not None:
        # Exclusive mode protects any existing report; parent creation is explicit.
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        with arguments.output.open("x", encoding="utf-8") as stream:
            json.dump(summary, stream, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
