"""Explicit single-attempt Groq smoke test; never run by the offline test suite."""

import argparse
import json
from dataclasses import asdict

from qdrant_client import QdrantClient

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder
from ecommerce_assistant.rag.pipeline import answer_question
from ecommerce_assistant.rag.presentation import present_answer
from ecommerce_assistant.retrieval.dense import DensePolicyIndex, PolicySearchRequest


def main() -> int:
    """Check configuration first; require --run before any model or service is touched."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="Allow one real generation attempt")
    parser.add_argument("--diagnostics", action="store_true",
                        help="Include bounded diagnostic categories, never raw drafts or prompts")
    parser.add_argument("--language", choices=("fr", "en"), default="fr",
                        help="Generation and presentation language for the explicit smoke test")
    args = parser.parse_args()
    try:
        settings = Settings()
    except ValueError:
        print(json.dumps({"status": "UNVERIFIED", "reason": "invalid_local_configuration"}))
        return 2
    if settings.groq_api_key is None or not settings.groq_api_key.get_secret_value().strip():
        print(json.dumps({"status": "UNVERIFIED", "reason": "groq_key_absent"}))
        return 2
    if not args.run:
        print(json.dumps({"status": "UNVERIFIED", "reason": "explicit_run_flag_required"}))
        return 2
    # No automatic repair, download, ingestion or index publication. At most one completion.
    settings = settings.model_copy(update={
        "groq_max_attempts": 1,
        "rag_diagnostics_enabled": args.diagnostics or settings.rag_diagnostics_enabled,
        "groq_response_language": args.language,
    })
    client = None
    try:
        client = QdrantClient(url=str(settings.qdrant_url),
                              timeout=settings.qdrant_timeout_seconds, check_compatibility=False)
        index = DensePolicyIndex(client, SentenceTransformerEmbedder(settings),
                                 settings.qdrant_collection)
        answer = answer_question(PolicySearchRequest(
            query="How many calendar days do I have to request a change-of-mind return?",
            category="returns", k=3,
        ), index=index, registry_path=settings.policies_registry, settings=settings)
        verified = answer.status == "answered" and bool(answer.citations)
        print(json.dumps({"status": "VERIFIED" if verified else "UNVERIFIED",
                          "scope": "One real documentary answer; not a faithfulness benchmark",
                          "answer": answer.model_dump(mode="json"),
                          "presentation": asdict(present_answer(answer, language=args.language))},
                         ensure_ascii=True, indent=2))
        return 0 if verified else 2
    except Exception:
        # Do not print raw HTTP/Pydantic errors, keys, provider content or local configuration.
        print(json.dumps({"status": "UNVERIFIED", "reason": "retrieval_or_generation_failed"}))
        return 2
    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    raise SystemExit(main())
