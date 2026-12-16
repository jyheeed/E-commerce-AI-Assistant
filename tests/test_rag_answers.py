"""Offline provenance checks using real ingested chunks and deterministic drafts."""

from collections.abc import Iterator
from pathlib import Path
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.ingestion.chunking import ChunkingConfig, PolicyChunk
from ecommerce_assistant.ingestion.policies import load_policy_corpus
from ecommerce_assistant.ingestion.registry import ingest_corpus, read_active_chunks
from ecommerce_assistant.rag.answers import CitationValidationError, assemble_answer
from ecommerce_assistant.rag.models import AnswerDraft, CitationReference, StructuredAnswer
from ecommerce_assistant.retrieval.dense import (
    PolicyHit,
    PolicySearchResponse,
    citation_for,
    snapshot_fingerprint,
)


@pytest.fixture(autouse=True)
def forbid_external_calls(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Fail if answer assembly unexpectedly attempts network or model inference."""
    from ecommerce_assistant.embeddings.dense import SentenceTransformerEmbedder

    blocked = Mock(side_effect=AssertionError("External access is forbidden in answer tests"))
    monkeypatch.setattr("socket.socket.connect", blocked)
    monkeypatch.setattr("socket.create_connection", blocked)
    monkeypatch.setattr(SentenceTransformerEmbedder, "encode", blocked)
    yield
    blocked.assert_not_called()


@pytest.fixture
def answer_context(policy_sources, tmp_path: Path):
    """Read authoritative test registry chunks without an encoder or vector server."""
    root, _ = policy_sources
    registry = tmp_path / "registry.sqlite3"
    ingest_corpus(load_policy_corpus(root / "manifest.json"), ChunkingConfig(), registry)
    chunks = read_active_chunks(registry)
    embedding = EmbeddingSpec(
        model_id="test", revision="test", dimension=3, max_sequence_length=1000,
        encoder_version="test", torch_version="test", transformers_version="test",
        tokenizers_version="test", device="cpu",
    )
    retrieval = make_retrieval(chunks, embedding)
    return chunks, embedding, retrieval


def make_retrieval(chunks: tuple[PolicyChunk, ...], embedding: EmbeddingSpec
                   ) -> PolicySearchResponse:
    """Represent deterministic evidence, without claiming a semantic retrieval test."""
    return PolicySearchResponse(
        query="What is the return procedure?", snapshot=snapshot_fingerprint(chunks, embedding),
        embedding=embedding, hits=tuple(
            PolicyHit(score=0.5, chunk=chunk, citation=citation_for(chunk)) for chunk in chunks
        ),
    )


def reference_for(chunk: PolicyChunk, snapshot: str) -> CitationReference:
    """Copy the fixture's actual location and use its complete text as an exact quote."""
    return CitationReference(
        chunk_id=chunk.metadata.chunk_id, document_id=chunk.metadata.document_id,
        version=chunk.metadata.version, snapshot=snapshot, quote=chunk.text,
        section_id=chunk.metadata.section_id, page_number=chunk.metadata.page_number,
    )


def draft_for(retrieval: PolicySearchResponse) -> AnswerDraft:
    """A predetermined example, not an LLM-generated answer."""
    return AnswerDraft(status="answered", text="Request a return; approval precedes a refund.",
                       citations=tuple(reference_for(hit.chunk, retrieval.snapshot)
                                       for hit in retrieval.hits))


def test_valid_answer_preserves_canonical_provenance_and_round_trips(answer_context):
    chunks, embedding, retrieval = answer_context
    result = assemble_answer(draft_for(retrieval), retrieval,
                             active_chunks=chunks, embedding=embedding)
    assert result.status == "answered"
    assert result.snapshot == retrieval.snapshot
    assert result.query == retrieval.query
    assert result.embedding == embedding
    assert set(result.retrieved_chunk_ids) == {chunk.metadata.chunk_id for chunk in chunks}
    assert len(result.citations) == 2
    for citation in result.citations:
        canonical = next(c for c in chunks
                         if c.metadata.chunk_id == citation.chunk.metadata.chunk_id)
        assert citation.chunk == canonical
        assert citation.snapshot == result.snapshot
        assert citation.quote in canonical.text
        assert citation.display_reference == f"[{citation.number}] {citation_for(canonical)}"
    restored = StructuredAnswer.model_validate_json(result.model_dump_json())
    assert restored == result


@pytest.mark.parametrize("changes", [
    {"chunk_id": "unknown"}, {"document_id": "policy-invented"}, {"version": "9.0.0"},
    {"snapshot": "0" * 64}, {"page_number": 3}, {"section_id": "RET-99"},
    {"quote": "A fabricated excerpt"},
])
def test_fabricated_citation_claims_are_rejected(answer_context, changes):
    chunks, embedding, retrieval = answer_context
    reference = reference_for(chunks[0], retrieval.snapshot).model_copy(update=changes)
    draft = AnswerDraft(status="answered", text="Predetermined example.", citations=(reference,))
    with pytest.raises(CitationValidationError):
        assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)


def test_active_but_not_retrieved_passage_cannot_be_cited(answer_context):
    chunks, embedding, retrieval = answer_context
    limited = retrieval.model_copy(update={"hits": retrieval.hits[:1]})
    reference = reference_for(chunks[1], retrieval.snapshot)
    draft = AnswerDraft(status="answered", text="Example.", citations=(reference,))
    with pytest.raises(CitationValidationError, match="retrieved passage"):
        assemble_answer(draft, limited, active_chunks=chunks, embedding=embedding)


@pytest.mark.parametrize("damage", ["snapshot", "embedding", "text", "metadata", "unknown_hit"])
def test_inconsistent_retrieval_is_rejected_even_when_abstaining(answer_context, damage):
    chunks, embedding, retrieval = answer_context
    if damage == "snapshot":
        retrieval = retrieval.model_copy(update={"snapshot": "f" * 64})
    elif damage == "embedding":
        retrieval = retrieval.model_copy(update={
            "embedding": embedding.model_copy(update={"revision": "other-revision"})
        })
    else:
        hit = retrieval.hits[0]
        updates = {"text": "An altered passage"} if damage == "text" else {
            "metadata": hit.chunk.metadata.model_copy(update={
                "version": "9.0.0"} if damage == "metadata" else {"chunk_id": "foreign"})
        }
        changed = hit.model_copy(update={"chunk": hit.chunk.model_copy(update=updates)})
        retrieval = retrieval.model_copy(update={"hits": (changed,)})
    draft = AnswerDraft(status="insufficient_context", abstention_reason="Insufficient evidence.")
    with pytest.raises(CitationValidationError):
        assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)


def test_registry_update_invalidates_previous_retrieval(answer_context):
    chunks, embedding, retrieval = answer_context
    changed = chunks[0].model_copy(update={"text": chunks[0].text + "\nUpdated source."})
    with pytest.raises(CitationValidationError, match="snapshot"):
        assemble_answer(draft_for(retrieval), retrieval,
                        active_chunks=(changed, *chunks[1:]), embedding=embedding)


def test_duplicate_authorized_ids_are_rejected(answer_context):
    chunks, embedding, retrieval = answer_context
    with pytest.raises(CitationValidationError, match="duplicate"):
        assemble_answer(draft_for(retrieval), retrieval,
                        active_chunks=(*chunks, chunks[0]), embedding=embedding)


def test_citations_are_deduplicated_and_sorted_independently_of_input_order(answer_context):
    chunks, embedding, retrieval = answer_context
    draft = draft_for(retrieval)
    repeated = draft.model_copy(update={
        "citations": (*reversed(draft.citations), *draft.citations)
    })
    first = assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)
    second = assemble_answer(repeated, retrieval, active_chunks=chunks, embedding=embedding)
    assert first == second
    assert [citation.number for citation in second.citations] == [1, 2]


def test_invalid_duplicate_is_not_hidden_by_normalization(answer_context):
    chunks, embedding, retrieval = answer_context
    reference = reference_for(chunks[0], retrieval.snapshot)
    bad = reference.model_copy(update={"version": "9.0.0"})
    draft = AnswerDraft(status="answered", text="Example.", citations=(reference, bad))
    with pytest.raises(CitationValidationError, match="provenance"):
        assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)


def test_two_exact_quotes_from_one_passage_are_preserved(answer_context):
    chunks, embedding, retrieval = answer_context
    reference = reference_for(chunks[0], retrieval.snapshot)
    shorter = reference.model_copy(update={"quote": chunks[0].text.splitlines()[0]})
    draft = AnswerDraft(status="answered", text="Example.", citations=(reference, shorter))
    result = assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)
    assert len(result.citations) == 2
    assert {c.quote for c in result.citations} == {reference.quote, shorter.quote}


def test_empty_context_supports_explicit_abstention(answer_context):
    chunks, embedding, retrieval = answer_context
    empty = retrieval.model_copy(update={"hits": ()})
    draft = AnswerDraft(status="insufficient_context", abstention_reason="No passages retrieved.")
    result = assemble_answer(draft, empty, active_chunks=chunks, embedding=embedding)
    assert result.status == "insufficient_context"
    assert result.text == ""
    assert result.citations == result.retrieved_chunk_ids == ()
    assert result.abstention_reason == "No passages retrieved."
    with pytest.raises(CitationValidationError, match="retrieved passage"):
        assemble_answer(draft_for(retrieval), empty, active_chunks=chunks, embedding=embedding)


def test_abstention_with_available_evidence_is_allowed(answer_context):
    chunks, embedding, retrieval = answer_context
    draft = AnswerDraft(status="insufficient_context", abstention_reason="Insufficient evidence.")
    result = assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)
    assert len(result.retrieved_chunk_ids) == 2
    assert result.citations == ()


def test_error_uses_a_bounded_code_without_provider_exception_text(answer_context):
    chunks, embedding, retrieval = answer_context
    draft = AnswerDraft(status="error", error_code="generation_unavailable")
    result = assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)
    assert result.error_code == "generation_unavailable"
    assert not result.text and not result.citations


@pytest.mark.parametrize("fields", [
    {"status": "answered", "text": "Answer without sources"},
    {"status": "insufficient_context"},
    {"status": "insufficient_context", "abstention_reason": " "},
    {"status": "insufficient_context", "abstention_reason": "Missing", "text": "Answer"},
    {"status": "insufficient_context", "abstention_reason": "Missing",
     "error_code": "invalid_output"},
    {"status": "error"},
    {"status": "error", "error_code": "generation_failed", "text": "Raw error"},
    {"status": "error", "error_code": "unbounded exception"},
    {"status": "unknown"},
])
def test_inconsistent_draft_states_are_rejected(fields):
    with pytest.raises(ValidationError):
        AnswerDraft.model_validate(fields)


def test_answered_state_rejects_empty_text_and_abstention_fields(answer_context):
    _, _, retrieval = answer_context
    fields = draft_for(retrieval).model_dump()
    for updates in ({"text": " "}, {"abstention_reason": "Missing"},
                    {"error_code": "invalid_output"}):
        with pytest.raises(ValidationError):
            AnswerDraft.model_validate({**fields, **updates})


@pytest.mark.parametrize("updates", [{"quote": " "}, {"page_number": True},
                                     {"page_number": 0}, {"display_reference": "Invented"}])
def test_citation_schema_rejects_invalid_or_extra_claims(answer_context, updates):
    chunks, _, retrieval = answer_context
    fields = reference_for(chunks[0], retrieval.snapshot).model_dump()
    with pytest.raises(ValidationError):
        CitationReference.model_validate({**fields, **updates})


def test_reference_display_ignores_untrusted_hit_label(answer_context):
    chunks, embedding, retrieval = answer_context
    retrieval.hits[0].citation = "Invented source at an untrusted URL"
    result = assemble_answer(draft_for(retrieval), retrieval,
                             active_chunks=chunks, embedding=embedding)
    assert "Invented" not in result.model_dump_json()


def test_page_metadata_is_checked_and_never_fabricated(answer_context):
    chunks, embedding, _ = answer_context
    # Synthetic page metadata fixture; extraction itself is covered in ingestion tests.
    pdf = chunks[0].model_copy(update={"metadata": chunks[0].metadata.model_copy(update={
        "document_type": "pdf", "source": "fixture/policy.pdf", "section_id": None,
        "page_number": 3,
    })})
    authority = (pdf,)
    retrieval = make_retrieval(authority, embedding)
    draft = draft_for(retrieval)
    result = assemble_answer(draft, retrieval, active_chunks=authority, embedding=embedding)
    assert "page 3" in result.citations[0].display_reference
    for wrong_page in (None, 2):
        bad = draft.citations[0].model_copy(update={"page_number": wrong_page})
        with pytest.raises(CitationValidationError, match="provenance"):
            assemble_answer(draft.model_copy(update={"citations": (bad,)}), retrieval,
                            active_chunks=authority, embedding=embedding)


def test_result_does_not_share_mutable_retrieval_state(answer_context):
    chunks, embedding, retrieval = answer_context
    result = assemble_answer(draft_for(retrieval), retrieval,
                             active_chunks=chunks, embedding=embedding)
    original = result.model_dump_json()
    retrieval.hits[0].chunk = chunks[0].model_copy(update={"text": "Later mutation"})
    assert result.model_dump_json() == original


def test_technical_citation_validity_does_not_prove_faithfulness(answer_context):
    chunks, embedding, retrieval = answer_context
    draft = draft_for(retrieval).model_copy(update={"text": "All refunds are instant."})
    result = assemble_answer(draft, retrieval, active_chunks=chunks, embedding=embedding)
    assert result.text == "All refunds are instant."  # Semantic evaluation is a later milestone.


def test_empty_authorized_snapshot_can_only_support_nonanswer_state(answer_context):
    _, embedding, _ = answer_context
    retrieval = make_retrieval((), embedding)
    draft = AnswerDraft(status="insufficient_context", abstention_reason="No active sources.")
    result = assemble_answer(draft, retrieval, active_chunks=(), embedding=embedding)
    assert result.citations == result.retrieved_chunk_ids == ()


@pytest.mark.parametrize("damage", ["snapshot", "retrieved_ids", "quote", "display", "number"])
def test_serialized_output_rejects_internal_inconsistencies(answer_context, damage):
    chunks, embedding, retrieval = answer_context
    result = assemble_answer(draft_for(retrieval), retrieval,
                             active_chunks=chunks, embedding=embedding)
    payload = result.model_dump()
    if damage == "retrieved_ids":
        payload["retrieved_chunk_ids"] = ()
    else:
        field, value = {
            "snapshot": ("snapshot", "0" * 64), "quote": ("quote", "Unknown excerpt"),
            "display": ("display_reference", "Invented source"), "number": ("number", 7),
        }[damage]
        payload["citations"][0][field] = value
    with pytest.raises(ValidationError):
        StructuredAnswer.model_validate(payload)


def test_model_copy_cannot_bypass_draft_state_validation(answer_context):
    chunks, embedding, retrieval = answer_context
    malformed = draft_for(retrieval).model_copy(update={"citations": ()})
    with pytest.raises(ValidationError):
        assemble_answer(malformed, retrieval, active_chunks=chunks, embedding=embedding)
