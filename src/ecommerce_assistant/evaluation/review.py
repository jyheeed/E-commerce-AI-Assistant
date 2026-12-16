"""Render a source-linked, editable R09 review sheet without validating annotations."""

import json
import re
from pathlib import Path

from ecommerce_assistant.evaluation.dataset import validate_dataset
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.retrieval.dense import citation_for

RELEVANCE_LABELS = {
    1: "partiellement pertinent",
    2: "pertinent",
    3: "directement pertinent et essentiel",
}


def _fenced_text(text: str) -> str:
    runs = re.findall(r"`+", text)
    fence = "`" * max(3, max((len(run) for run in runs), default=0) + 1)
    return f"{fence}text\n{text}\n{fence}"


def build_r09_review(
    data_dir: Path,
    manifest_path: Path,
    registry_path: Path,
) -> str:
    """Validate every dataset reference, then render the exact linked source text."""
    report = validate_dataset(data_dir, manifest_path, registry_path)
    questions_file = json.loads((data_dir / "questions.json").read_text(encoding="utf-8"))
    qrels_file = json.loads((data_dir / "qrels.json").read_text(encoding="utf-8"))
    answers_file = json.loads(
        (data_dir / "reference_answers.json").read_text(encoding="utf-8")
    )
    corpus = load_policy_corpus(manifest_path)
    documents = {doc.descriptor.document_id: doc for doc in corpus.documents}
    chunks = {chunk.metadata.chunk_id: chunk for chunk in read_active_chunks(registry_path)}
    qrels_by_question: dict[str, list[dict]] = {}
    for qrel in qrels_file["qrels"]:
        qrels_by_question.setdefault(qrel["question_id"], []).append(qrel)
    answers = {answer["question_id"]: answer for answer in answers_file["answers"]}

    lines = [
        "# R09 — fiche de revue humaine",
        "",
        f"Jeu : `{questions_file['dataset_id']}` — {report.questions} questions, "
        f"{report.qrels} qrels.",
        "",
        "**Toutes les annotations restent `PENDING_HUMAN_REVIEW`.** Cette fiche "
        "facilite leur vérification ; elle ne constitue pas une validation humaine.",
        "Les passages ci-dessous sont lus tels quels depuis le registre actif. "
        "Cette fiche ne modifie ni les données ni leurs statuts.",
        "",
        "Certaines formulations françaises sont des propositions linguistiques : "
        "les caractères d’origine remplacés par `?` ne sont pas récupérables depuis "
        "les fichiers disponibles. Vérifier chaque proposition dans "
        "[le relevé avant/après](R09_ENCODING_PROPOSALS.md) avant validation.",
        "",
        "## Consignes",
        "",
        "Pour chaque question, les deux membres indiquent séparément si la question "
        "et la réponse proposée conviennent, puis corrigent le texte si nécessaire. "
        "Pour chaque passage, vérifier l'UUID, la source/version, le texte exact et "
        "le niveau : 0 non pertinent (paire omise), 1 partiel, 2 pertinent, "
        "3 directement pertinent et essentiel. Ne pas remplacer un qrel sans passage "
        "actif correspondant. Les questions sans réponse doivent conserver zéro "
        "passage pertinent si la revue confirme ce statut.",
        "",
    ]
    for question in questions_file["questions"]:
        question_id = question["question_id"]
        answer = answers[question_id]
        question_qrels = qrels_by_question.get(question_id, [])
        source_lines = []
        for source in question["source_document_versions"]:
            document = documents[source["document_id"]]
            source_lines.append(
                f"- `{source['document_id']}` — {document.descriptor.document_name}, "
                f"v{source['version']} (`{document.descriptor.filename}`)"
            )
        lines.extend(
            [
                f"## {question_id}",
                "",
                f"- **Langue :** {question['language']}",
                f"- **Split :** {question['split']}",
                f"- **Catégorie / type :** `{question['category']}` / "
                f"`{question['question_type']}`",
                f"- **Possibilité de réponse proposée :** `{question['answerability']}`",
                f"- **Statut :** `{question['human_review_status']}`",
                "- **Question :**",
                "",
                _fenced_text(question["text"]),
                "",
                "- **Réponse de référence proposée "
                f"({answer['human_review_status']}) :**",
                "",
                _fenced_text(answer["answer"]),
                "",
                "- **Documents sources proposés :**",
                *(source_lines or ["- Aucun document source proposé."]),
                "",
                "- **Validation question/réponse — membre A :** [ ] Acceptée "
                "[ ] À corriger — commentaire :",
                "- **Validation question/réponse — membre B :** [ ] Acceptée "
                "[ ] À corriger — commentaire :",
                "- **Correction éventuelle de la question/réponse :**",
                "",
            ]
        )
        if not question_qrels:
            lines.extend(
                [
                    "**Passages pertinents proposés : aucun.** Cette absence est "
                    "intentionnelle pour une question déclarée sans réponse.",
                    "",
                ]
            )
        for qrel in question_qrels:
            chunk = chunks[qrel["passage_id"]]
            metadata = chunk.metadata
            lines.extend(
                [
                    f"### Passage `{qrel['passage_id']}`",
                    "",
                    f"- **Document / version :** `{qrel['document_id']}` "
                    f"v{qrel['document_version']}",
                    f"- **Section / page :** `{qrel['section_id']}` / "
                    f"{metadata.page_number if metadata.page_number is not None else 'sans page'}",
                    f"- **Niveau proposé :** {qrel['relevance']} — "
                    f"{RELEVANCE_LABELS[qrel['relevance']]}",
                    f"- **Statut du qrel :** `{qrel['human_review_status']}`",
                    f"- **Citation canonique :** {citation_for(chunk)}",
                    "- **Texte exact du passage actif :**",
                    "",
                    _fenced_text(chunk.text),
                    "",
                    "- **Validation du passage/niveau — membre A :** [ ] Accepté "
                    "[ ] À corriger — commentaire :",
                    "- **Validation du passage/niveau — membre B :** [ ] Accepté "
                    "[ ] À corriger — commentaire :",
                    "- **Correction éventuelle du qrel ou du passage :**",
                    "",
                ]
            )
        lines.extend(["---", ""])
    return "\n".join(lines)
