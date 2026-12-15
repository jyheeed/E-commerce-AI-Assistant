"""Record a small real-inference smoke demonstration, not a scientific benchmark."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder
from ecommerce_assistant.retrieval.dense import DensePolicyIndex, PolicySearchRequest

EXAMPLES = (
    ("How many calendar days do I have to request a change-of-mind return?", "RET-01"),
    ("When will an approved refund be initiated?", "REF-03"),
    ("What does standard shipping cost for an order below BRL 300?", "SHP-03"),
)


def main() -> int:
    """Save exact retrieved evidence and measured timings without inventing metrics."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Choose a new output file; existing demonstrations are not replaced")
    settings = Settings()
    embedder = SentenceTransformerEmbedder(settings)
    client = QdrantClient(url=str(settings.qdrant_url), timeout=settings.qdrant_timeout_seconds)
    examples = []
    try:
        index = DensePolicyIndex(client, embedder, settings.qdrant_collection)
        for position, (question, expected_section) in enumerate(EXAMPLES):
            start = perf_counter()
            response = index.search(settings.policies_registry, PolicySearchRequest(
                query=question, k=3
            ))
            elapsed = perf_counter() - start
            examples.append({
                "expected_section": expected_section,
                "found_in_top_3": any(hit.chunk.metadata.section_id == expected_section
                                      for hit in response.hits),
                "elapsed_seconds": elapsed, "includes_model_load": position == 0,
                "response": response.model_dump(mode="json"),
            })
        server = client.info().model_dump(mode="json")
    finally:
        client.close()
    report = {
        "scope": "Three hand-picked English smoke examples, not benchmark metrics",
        "created_at": datetime.now(UTC).isoformat(), "server": server,
        "embedding": embedder.spec.model_dump(), "examples": examples,
        "all_examples_found_expected_section": all(e["found_in_top_3"] for e in examples),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
    print(json.dumps({
        "output": str(args.output),
        "examples": [{"question": e["response"]["query"],
                      "expected_section": e["expected_section"],
                      "found_in_top_3": e["found_in_top_3"],
                      "retrieved_sections": [hit["chunk"]["metadata"]["section_id"]
                                             for hit in e["response"]["hits"]]}
                     for e in examples],
    }, indent=2))
    return 0 if report["all_examples_found_expected_section"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
