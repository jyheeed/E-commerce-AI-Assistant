"""Validate human-reviewable retrieval questions against active source passages."""

import argparse
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Literal, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ecommerce_assistant.ingestion.policies import PolicyCategory, load_policy_corpus
from ecommerce_assistant.ingestion.registry import read_active_chunks

ReviewStatus = Literal["DRAFT", "PENDING_HUMAN_REVIEW", "HUMAN_VALIDATED"]
QuestionType = Literal[
    "factual", "paraphrased", "lexical", "multi_document", "conditional", "unanswerable"
]
_ModelT = TypeVar("_ModelT", bound=BaseModel)
_SUSPICIOUS_REPLACEMENT = re.compile(r"(?<=\w)\?(?=\w)")


class DocumentVersionRef(BaseModel):
    """A source document identity tied to the manifest's current version."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    document_id: str = Field(pattern=r"^policy-[a-z]+(?:-[a-z]+)*$")
    version: str = Field(pattern=r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


class QuestionRecord(BaseModel):
    """One retrieval candidate with an explicit split and review state."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    question_id: str = Field(pattern=r"^q-\d{3}$")
    text: str = Field(min_length=8)
    language: Literal["en", "fr"]
    category: PolicyCategory
    question_type: QuestionType
    split: Literal["development", "test"]
    intent_group: str = Field(min_length=1)
    answerability: Literal["answerable", "unanswerable"]
    source_document_versions: tuple[DocumentVersionRef, ...]
    relevant_passage_ids: tuple[str, ...]
    human_review_status: ReviewStatus


class QuestionsFile(BaseModel):
    """Versioned question set; expected count prevents silent truncation."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    format_version: Literal[1]
    dataset_id: str = Field(min_length=1)
    annotation_status: ReviewStatus
    expected_question_count: int = Field(gt=0)
    questions: tuple[QuestionRecord, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_expected_count(self) -> "QuestionsFile":
        if self.expected_question_count != len(self.questions):
            raise ValueError("Question count differs from expected_question_count")
        return self


class QrelRecord(BaseModel):
    """A sparse, non-zero query/passage relevance judgment."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    question_id: str
    passage_id: str
    relevance: int = Field(ge=1, le=3)
    document_id: str
    document_version: str
    section_id: str = Field(min_length=1)
    human_review_status: ReviewStatus


class QrelsFile(BaseModel):
    """Sparse graded qrels; omitted query/passage pairs have grade zero."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    format_version: Literal[1]
    dataset_id: str = Field(min_length=1)
    omitted_pair_relevance: Literal[0]
    relevance_scale: dict[str, str]
    qrels: tuple[QrelRecord, ...]

    @model_validator(mode="after")
    def validate_scale(self) -> "QrelsFile":
        expected = {
            "0": "non_relevant",
            "1": "partially_relevant",
            "2": "relevant",
            "3": "directly_relevant_and_essential",
        }
        if self.relevance_scale != expected:
            raise ValueError("Unexpected relevance scale")
        return self


class ReferenceAnswer(BaseModel):
    """A source-grounded reference answer, pending human confirmation."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    question_id: str
    answer: str = Field(min_length=1)
    answerability: Literal["answerable", "unanswerable"]
    source_passage_ids: tuple[str, ...]
    source_document_versions: tuple[DocumentVersionRef, ...]
    human_review_status: ReviewStatus


class ReferenceAnswersFile(BaseModel):
    """One draft reference answer for every candidate question."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    format_version: Literal[1]
    dataset_id: str = Field(min_length=1)
    answers: tuple[ReferenceAnswer, ...] = Field(min_length=1)


class DatasetValidationReport(BaseModel):
    """Counts from validation; no retrieval scores or human judgments are implied."""

    questions: int
    qrels: int
    unanswerable_questions: int
    questions_pending_human_review: int
    qrels_pending_human_review: int
    answers_pending_human_review: int
    active_passages_checked: int
    by_category: dict[str, int]
    by_language: dict[str, int]
    by_split: dict[str, int]


def _read_json_model(path: Path, model: type[_ModelT]) -> _ModelT:
    """Read one UTF-8 data file and preserve Pydantic's actionable validation errors."""
    return model.model_validate_json(path.read_text(encoding="utf-8"))


def _normalized_question(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(re.sub(r"[^\w]+", " ", normalized).split())


def _validate_text_encoding(text: str, *, field: str) -> None:
    if "\ufffd" in text or _SUSPICIOUS_REPLACEMENT.search(text):
        raise ValueError(f"Suspicious text encoding marker in {field}")


def validate_dataset(
    data_dir: Path,
    manifest_path: Path,
    registry_path: Path,
) -> DatasetValidationReport:
    """Validate IDs, provenance, references, review status, duplicates and split leakage."""
    questions_file = _read_json_model(data_dir / "questions.json", QuestionsFile)
    qrels_file = _read_json_model(data_dir / "qrels.json", QrelsFile)
    answers_file = _read_json_model(data_dir / "reference_answers.json", ReferenceAnswersFile)
    dataset_ids = {
        questions_file.dataset_id,
        qrels_file.dataset_id,
        answers_file.dataset_id,
    }
    if len(dataset_ids) != 1:
        raise ValueError("Dataset IDs differ between questions, qrels and reference answers")

    if len(questions_file.questions) != questions_file.expected_question_count:
        raise ValueError("Question set is incomplete")
    question_by_id = {question.question_id: question for question in questions_file.questions}
    if len(question_by_id) != len(questions_file.questions):
        raise ValueError("Duplicate question_id")

    normalized_questions: dict[str, str] = {}
    intent_splits: dict[str, set[str]] = defaultdict(set)
    for question in questions_file.questions:
        _validate_text_encoding(question.text, field=f"question {question.question_id}")
        normalized = _normalized_question(question.text)
        if normalized in normalized_questions:
            raise ValueError(
                f"Duplicate question text: {normalized_questions[normalized]} and "
                f"{question.question_id}"
            )
        normalized_questions[normalized] = question.question_id
        intent_splits[question.intent_group].add(question.split)
    leaked_intents = sorted(group for group, splits in intent_splits.items() if len(splits) > 1)
    if leaked_intents:
        raise ValueError(f"Intent groups leak across splits: {', '.join(leaked_intents)}")

    corpus = load_policy_corpus(manifest_path)
    documents = {document.descriptor.document_id: document for document in corpus.documents}
    active_chunks = read_active_chunks(registry_path)
    chunks_by_id = {chunk.metadata.chunk_id: chunk for chunk in active_chunks}
    if len(chunks_by_id) != len(active_chunks):
        raise ValueError("Active registry contains duplicate passage IDs")
    if not chunks_by_id:
        raise ValueError("Active registry has no passages")
    for chunk in active_chunks:
        metadata = chunk.metadata
        document = documents.get(metadata.document_id)
        if document is None:
            raise ValueError(f"Active passage references an unknown document: {metadata.chunk_id}")
        if (metadata.version != document.descriptor.version
                or metadata.file_hash != document.file_hash):
            raise ValueError(f"Active passage is stale for the current source: {metadata.chunk_id}")

    qrel_by_question: dict[str, list[QrelRecord]] = defaultdict(list)
    seen_pairs: set[tuple[str, str]] = set()
    for qrel in qrels_file.qrels:
        if qrel.question_id not in question_by_id:
            raise ValueError(f"Qrel references an unknown question: {qrel.question_id}")
        pair = (qrel.question_id, qrel.passage_id)
        if pair in seen_pairs:
            raise ValueError(f"Duplicate qrel pair: {qrel.question_id}/{qrel.passage_id}")
        seen_pairs.add(pair)
        chunk = chunks_by_id.get(qrel.passage_id)
        if chunk is None:
            try:
                UUID(qrel.passage_id)
            except ValueError as exc:
                raise ValueError(f"Invalid passage UUID: {qrel.passage_id}") from exc
            raise ValueError(f"Qrel references an inactive or unknown passage: {qrel.passage_id}")
        metadata = chunk.metadata
        if (qrel.document_id != metadata.document_id
                or qrel.document_version != metadata.version
                or qrel.section_id != metadata.section_id):
            raise ValueError(f"Qrel provenance differs from active passage: {qrel.passage_id}")
        current_document = documents[qrel.document_id]
        if qrel.document_version != current_document.descriptor.version:
            raise ValueError(f"Qrel references an obsolete document version: {qrel.document_id}")
        qrel_by_question[qrel.question_id].append(qrel)

    answers_by_id = {answer.question_id: answer for answer in answers_file.answers}
    if len(answers_by_id) != len(answers_file.answers):
        raise ValueError("Duplicate reference answer")
    if set(answers_by_id) != set(question_by_id):
        raise ValueError("Reference answers are missing or contain unknown question IDs")

    for question_id, question in question_by_id.items():
        qrels = qrel_by_question.get(question_id, [])
        qrel_passage_ids = {qrel.passage_id for qrel in qrels}
        question_passage_ids = set(question.relevant_passage_ids)
        if len(question_passage_ids) != len(question.relevant_passage_ids):
            raise ValueError(f"Duplicate relevant passage ID for {question_id}")
        if qrel_passage_ids != question_passage_ids:
            raise ValueError(f"Question passage IDs differ from qrels for {question_id}")
        source_versions = {
            (qrel.document_id, qrel.document_version) for qrel in qrels
        }
        question_sources = {
            (source.document_id, source.version)
            for source in question.source_document_versions
        }
        if question_sources != source_versions:
            raise ValueError(f"Question source versions differ from qrels for {question_id}")
        if len(question_sources) != len(question.source_document_versions):
            raise ValueError(f"Duplicate source document for {question_id}")
        if question.answerability == "unanswerable" and (qrels or question_sources):
            raise ValueError(f"Unanswerable question has a relevant passage: {question_id}")
        if question.answerability == "answerable" and not qrels:
            raise ValueError(f"Answerable question has no qrels: {question_id}")

        answer = answers_by_id[question_id]
        _validate_text_encoding(answer.answer, field=f"reference answer {question_id}")
        answer_passage_ids = set(answer.source_passage_ids)
        answer_sources = {
            (source.document_id, source.version)
            for source in answer.source_document_versions
        }
        if (answer.answerability != question.answerability
                or answer_passage_ids != qrel_passage_ids
                or answer_sources != question_sources):
            raise ValueError(f"Reference answer provenance differs for {question_id}")

    return DatasetValidationReport(
        questions=len(question_by_id),
        qrels=len(qrels_file.qrels),
        unanswerable_questions=sum(
            question.answerability == "unanswerable"
            for question in questions_file.questions
        ),
        questions_pending_human_review=sum(
            question.human_review_status == "PENDING_HUMAN_REVIEW"
            for question in questions_file.questions
        ),
        qrels_pending_human_review=sum(
            qrel.human_review_status == "PENDING_HUMAN_REVIEW"
            for qrel in qrels_file.qrels
        ),
        answers_pending_human_review=sum(
            answer.human_review_status == "PENDING_HUMAN_REVIEW"
            for answer in answers_file.answers
        ),
        active_passages_checked=len(active_chunks),
        by_category=dict(sorted(Counter(
            question.category for question in questions_file.questions
        ).items())),
        by_language=dict(sorted(Counter(
            question.language for question in questions_file.questions
        ).items())),
        by_split=dict(sorted(Counter(
            question.split for question in questions_file.questions
        ).items())),
    )


def main() -> None:
    """Validate the checked-in evaluation draft against the active local registry."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("evaluation/data"))
    parser.add_argument("--manifest", type=Path, default=Path("data/policies/manifest.json"))
    parser.add_argument(
        "--registry", type=Path, default=Path("data/processed/policies/registry.sqlite3")
    )
    arguments = parser.parse_args()
    report = validate_dataset(arguments.data_dir, arguments.manifest, arguments.registry)
    print(report.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
