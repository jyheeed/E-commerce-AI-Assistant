"""Explicitly download authorized baseline caches and record real inference probes."""

import argparse
import json
from pathlib import Path

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder
from ecommerce_assistant.embeddings.sparse import FastEmbedSparseEmbedder
from ecommerce_assistant.retrieval.reranking import CrossEncoderReranker


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download-authorized", action="store_true", required=True)
    args = parser.parse_args()
    settings = Settings()
    result = {}
    dense = SentenceTransformerEmbedder(settings)
    try:
        result["dense"] = {
            "status": "verified",
            "dimensions": len(dense.encode(["return policy"])[0]),
        }
    except Exception as error:
        result["dense"] = {"status": "error", "kind": type(error).__name__}
    sparse = FastEmbedSparseEmbedder(settings, allow_download=args.download_authorized)
    try:
        vector = sparse.encode_query("return refund policy")
        result["sparse"] = {
            "status": "verified",
            "nonzero": len(vector.indices),
            "spec": sparse.spec.model_dump(),
        }
    except Exception as error:
        result["sparse"] = {"status": "error", "kind": type(error).__name__}
    reranker = CrossEncoderReranker(settings, allow_download=args.download_authorized)
    try:
        model = reranker._get_model()
        scores = model.predict([("return deadline", "Request a return within 14 calendar days.")])
        result["cross_encoder"] = {
            "status": "verified",
            "score": float(scores[0]),
            "spec": reranker.spec.model_dump(),
        }
    except Exception as error:
        result["cross_encoder"] = {"status": "error", "kind": str(error)}
    output = Path(".cache/final_validation/model_check.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
