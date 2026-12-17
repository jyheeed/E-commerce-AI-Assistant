"""Export two independent review CSVs; apply only explicit matching human approvals."""

import argparse
import csv
import hashlib
import json
from pathlib import Path


def snapshot_hash(root: Path) -> str:
    return hashlib.sha256(
        b"".join(
            (root / name).read_bytes()
            for name in ("questions.json", "qrels.json", "reference_answers.json")
        )
    ).hexdigest()


def export_review(root: Path, output: Path) -> None:
    questions = json.loads((root / "questions.json").read_text(encoding="utf-8"))
    answers = json.loads((root / "reference_answers.json").read_text(encoding="utf-8"))
    by_id = {a["question_id"]: a["answer"] for a in answers["answers"]}
    digest = snapshot_hash(root)
    with output.open("x", encoding="utf-8", newline="") as stream:
        fields = [
            "question_id",
            "question",
            "proposed_answer",
            "snapshot_sha256",
            "decision",
            "reviewer",
            "notes",
        ]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for q in questions["questions"]:
            writer.writerow(
                {
                    "question_id": q["question_id"],
                    "question": q["text"],
                    "proposed_answer": by_id[q["question_id"]],
                    "snapshot_sha256": digest,
                }
            )


def apply_reviews(root: Path, first: Path, second: Path) -> int:
    digest = snapshot_hash(root)

    def read(path):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        if any(r["snapshot_sha256"] != digest for r in rows):
            raise ValueError("Review snapshot is stale; annotations changed")
        if len({r["question_id"] for r in rows}) != len(rows):
            raise ValueError("Duplicate review IDs")
        return {r["question_id"]: r for r in rows}

    left, right = read(first), read(second)
    expected_ids = {
        q["question_id"]
        for q in json.loads((root / "questions.json").read_text(encoding="utf-8"))["questions"]
    }
    if set(left) != expected_ids or set(right) != expected_ids:
        raise ValueError("Review IDs must exactly match the annotation snapshot")
    approved = set()
    for question_id in left.keys() & right.keys():
        a, b = left[question_id], right[question_id]
        if a["decision"] == "APPROVED" and b["decision"] == "APPROVED":
            if (
                not a["reviewer"].strip()
                or not b["reviewer"].strip()
                or a["reviewer"] == b["reviewer"]
            ):
                raise ValueError("Two distinct named reviewers are required")
            approved.add(question_id)
    if not approved:
        raise ValueError("No matching approvals by two human reviewers")
    for filename in ("questions.json", "reference_answers.json", "qrels.json"):
        if (root / filename).with_suffix(".json.before-human-review").exists():
            raise FileExistsError("Existing review backup must be preserved")
    for filename, key in (
        ("questions.json", "questions"),
        ("reference_answers.json", "answers"),
        ("qrels.json", "qrels"),
    ):
        path = root / filename
        data = json.loads(path.read_text(encoding="utf-8"))
        backup = path.with_suffix(path.suffix + ".before-human-review")
        if backup.exists():
            raise FileExistsError("Preserve the existing review backup before another application")
        backup.write_bytes(path.read_bytes())
        for record in data[key]:
            if record["question_id"] in approved:
                record["human_review_status"] = "HUMAN_VALIDATED"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(approved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("evaluation/data"))
    parser.add_argument("--export", type=Path)
    parser.add_argument("--apply", type=Path, nargs=2)
    parser.add_argument("--confirm-human-review", action="store_true")
    args = parser.parse_args()
    if args.export:
        export_review(args.data_dir, args.export)
    elif args.apply and args.confirm_human_review:
        print(apply_reviews(args.data_dir, *args.apply))
    else:
        parser.error("Export a review, or explicitly confirm applying two completed human reviews")


if __name__ == "__main__":
    main()
