"""Generate a human-review sheet after validating R09 references against active sources."""

import argparse
import re
from pathlib import Path

from ecommerce_assistant.evaluation.review import build_r09_review


def _has_reviewer_edits(text: str) -> bool:
    return bool(
        re.search(r"\[[xX]\]", text)
        or re.search(r"commentaire :[ \t]*\S", text)
        or re.search(r"Correction éventuelle[^:\n]*:\*\*[ \t]*\S", text)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("evaluation/data"))
    parser.add_argument("--manifest", type=Path, default=Path("data/policies/manifest.json"))
    parser.add_argument(
        "--registry", type=Path, default=Path("data/processed/policies/registry.sqlite3")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("evaluation/review/R09_HUMAN_REVIEW.md")
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="regenerate only if the existing sheet has no reviewer edits",
    )
    arguments = parser.parse_args()
    document = build_r09_review(
        arguments.data_dir, arguments.manifest, arguments.registry
    )
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    if arguments.output.exists():
        if not arguments.overwrite:
            parser.error("review sheet already exists; use --overwrite only before review edits")
        existing = arguments.output.read_text(encoding="utf-8")
        if _has_reviewer_edits(existing):
            parser.error("review sheet contains human edits and cannot be overwritten")
    mode = "w" if arguments.overwrite else "x"
    with arguments.output.open(mode, encoding="utf-8", newline="\n") as review_file:
        review_file.write(document)
    print(f"Generated {arguments.output}; source references passed structural validation.")


if __name__ == "__main__":
    main()
