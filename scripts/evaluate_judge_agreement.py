"""Compute judge/human agreement from genuinely completed statement reviews, offline."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from ecommerce_assistant.evaluation.generation import judge_agreement


def evaluate_review(path: Path) -> dict:
    """Require explicit comparable boolean labels and a named human reviewer."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(not row["reviewer"].strip() for row in rows):
        raise ValueError("Named human statement reviews are required")
    labels = {"true": True, "false": False}
    automatic, human = [], []
    identities = set()
    for row in rows:
        identity = (row["question_id"], row["method"], row["statement_index"])
        if identity in identities or not row["statement"].strip():
            raise ValueError("Duplicate or empty reviewed statement")
        identities.add(identity)
        try:
            automatic.append(labels[row["automatic_supported"].strip().lower()])
            human.append(labels[row["human_supported"].strip().lower()])
        except KeyError as exc:
            raise ValueError("Complete every statement with true or false") from exc
    return {
        "scope": "human_vs_automatic_statement_support_not_overall_correctness",
        "review_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "reviewers": sorted({row["reviewer"].strip() for row in rows}),
        **judge_agreement(automatic, human),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate_review(args.review)
    with args.output.open("x", encoding="utf-8") as output:
        output.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()
