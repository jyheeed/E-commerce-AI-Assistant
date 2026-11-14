"""Local text extraction with page provenance; no OCR or network access."""

from io import BytesIO
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SourcePage(BaseModel):
    """Normalized extracted text and a physical PDF page number when applicable."""

    model_config = ConfigDict(frozen=True)
    text: str
    page_number: int | None = Field(default=None, ge=1)


def normalize_newlines(text: str) -> str:
    """Normalize only line endings; preserve content and spacing otherwise."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def extract_pages(payload: bytes, document_type: Literal["markdown", "text", "pdf"]
                  ) -> tuple[SourcePage, ...]:
    """Extract UTF-8 text or text-based PDF; reject encrypted and textless PDFs."""
    if document_type != "pdf":
        text = normalize_newlines(payload.decode("utf-8-sig"))
        if not text.strip():
            raise ValueError("Document contains no text")
        return (SourcePage(text=text),)
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError

    try:
        reader = PdfReader(BytesIO(payload), strict=True)
        if reader.is_encrypted:
            raise ValueError("Encrypted PDF is unsupported; provide an unencrypted source")
        pages = tuple(SourcePage(text=normalize_newlines(page.extract_text() or ""), page_number=i)
                      for i, page in enumerate(reader.pages, start=1))
    except PdfReadError as error:
        raise ValueError("Invalid PDF source") from error
    if not any(page.text.strip() for page in pages):
        raise ValueError("PDF contains no extractable text; OCR is not implemented")
    return pages
