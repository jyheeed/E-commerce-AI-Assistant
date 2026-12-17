"""Publish verified snapshots to an explicitly labelled persistent local Qdrant demo."""

import argparse
import json
from pathlib import Path

from ecommerce_assistant.config import Settings
from ecommerce_assistant.services import qdrant_client, retrieval_service


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-path", type=Path, default=Path("data/processed/qdrant_demo"))
    parser.add_argument("--confirm-indexing", action="store_true", required=True)
    args = parser.parse_args()
    settings = Settings(qdrant_local_path=args.local_path)
    client = qdrant_client(settings)
    try:
        service = retrieval_service(settings, client)
        report = {
            "backend": "local_persistent_demo_not_server",
            "dense": service.base.dense_index.synchronize(settings.policies_registry),
            "sparse": service.base.sparse_index.synchronize(settings.policies_registry),
        }
        print(json.dumps(report, indent=2))
    finally:
        client.close()


if __name__ == "__main__":
    main()
