"""Localized views over validated answers; no source validation or text repair."""

from dataclasses import dataclass
from typing import Literal

from ecommerce_assistant.rag.models import AnswerStatus, StructuredAnswer

PresentationLanguage = Literal["fr", "en"]
DEMONSTRATION_NOTICES = {
    "fr": "Documents synthétiques de démonstration : ces politiques ne sont pas des conditions "
          "officielles Olist ni des règles générales de droit des consommateurs.",
    "en": "Synthetic demonstration documents: these policies are not official Olist terms "
          "or general statements of consumer law.",
}
ERROR_MESSAGES = {
    "fr": {
        "generation_unavailable": "Le service de génération est indisponible.",
        "generation_failed": "Une erreur technique empêche de fournir une réponse.",
        "invalid_output": "La réponse a été rejetée car sa sortie n'est pas vérifiable.",
    },
    "en": {
        "generation_unavailable": "The generation service is unavailable.",
        "generation_failed": "A technical error prevents an answer.",
        "invalid_output": "The answer was rejected because its output could not be verified.",
    },
}


@dataclass(frozen=True)
class AnswerPresentation:
    """Display-only content; the separate StructuredAnswer remains the source authority."""

    status: AnswerStatus
    language: PresentationLanguage
    text: str
    demonstration_notice: str | None
    references: tuple[str, ...]

    def render_text(self) -> str:
        """Render the metadata notice before the body and canonical references after it."""
        blocks = [self.demonstration_notice, self.text, "\n".join(self.references)]
        return "\n\n".join(block for block in blocks if block)


def present_answer(answer: StructuredAnswer, *, language: PresentationLanguage = "fr"
                   ) -> AnswerPresentation:
    """Present an already validated answer without modifying its citations or model text.

    Source scope comes only from cited canonical metadata, never model statements.
    This function does not authorize sources; callers must retain canonical assembly.
    Language is an explicit display preference, not an unreliable text classifier.
    """
    if language not in {"fr", "en"}:
        raise ValueError("Presentation supports fr or en")
    notice = (DEMONSTRATION_NOTICES[language]
              if any(c.chunk.metadata.synthetic for c in answer.citations) else None)
    if answer.status == "answered":
        text = answer.text
    elif answer.status == "insufficient_context":
        text = answer.abstention_reason or ""
    else:
        text = ERROR_MESSAGES[language][answer.error_code or "generation_failed"]
    return AnswerPresentation(
        status=answer.status, language=language, text=text, demonstration_notice=notice,
        references=tuple(c.display_reference for c in answer.citations),
    )
