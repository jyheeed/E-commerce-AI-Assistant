"""Pure offline assembly against trusted active chunks and retrieved evidence."""

from ecommerce_assistant.embeddings.dense import EmbeddingSpec
from ecommerce_assistant.ingestion.chunking import PolicyChunk
from ecommerce_assistant.rag.models import (
    AnswerDraft,
    CitationFailureCode,
    CitationReference,
    RetrievalTrace,
    StructuredAnswer,
    ValidatedCitation,
)
from ecommerce_assistant.retrieval.dense import PolicySearchResponse, snapshot_fingerprint
from ecommerce_assistant.retrieval.snapshot import corpus_fingerprint


class CitationValidationError(ValueError):
    """Reject provenance claims with fixed diagnostics that do not echo source text."""

    def __init__(self, message: str, *, code: CitationFailureCode = "other_provenance_error"
                 ) -> None:
        super().__init__(message)
        self.code = code


def citation_from_passage_id(passage_id: str, retrieval: PolicySearchResponse) -> CitationReference:
    """Resolve an explicit whole-passage selection, never repair a provider quotation.

    The transport contract selects complete passages and accepts no free quote or
    metadata claims. This produces an untrusted reference, not a validated answer;
    assemble_answer must still check it against the full independent active snapshot.
    """
    chunk = next((hit.chunk for hit in retrieval.hits
                  if hit.chunk.metadata.chunk_id == passage_id), None)
    if chunk is None:
        raise CitationValidationError("Citation does not refer to a retrieved passage",
                                      code="unknown_citation_id")
    metadata = chunk.metadata
    return CitationReference(
        chunk_id=metadata.chunk_id, document_id=metadata.document_id,
        version=metadata.version, snapshot=retrieval.snapshot, quote=chunk.text,
        page_number=metadata.page_number, section_id=metadata.section_id,
    )


def assemble_answer(
    draft: AnswerDraft,
    retrieval: PolicySearchResponse,
    *,
    active_chunks: tuple[PolicyChunk, ...],
    embedding: EmbeddingSpec,
) -> StructuredAnswer:
    """Validate a draft against a complete trusted registry snapshot and retrieval subset.

    The caller supplies active chunks and embedding configuration independently of
    the provider. No registry, vector store, model or network is accessed here.
    Failures raise explicitly; they are never silently converted into an abstention.
    This validates technical provenance, not semantic entailment of the answer.
    """
    # Reparse dumps to check even instances created with model_copy/model_construct.
    draft = AnswerDraft.model_validate(draft.model_dump())
    retrieval = PolicySearchResponse.model_validate(retrieval.model_dump())
    chunks = tuple(PolicyChunk.model_validate(chunk.model_dump()) for chunk in active_chunks)
    embedding = EmbeddingSpec.model_validate(embedding.model_dump())
    active = {chunk.metadata.chunk_id: chunk for chunk in chunks}
    if len(active) != len(chunks):
        raise CitationValidationError("Authorized snapshot contains duplicate passage IDs",
                                      code="duplicate_active_id")
    snapshot = snapshot_fingerprint(chunks, embedding)
    if retrieval.snapshot != snapshot or retrieval.embedding != embedding:
        raise CitationValidationError(
            "Retrieval snapshot or embedding differs from authorized state",
            code="snapshot_mismatch" if retrieval.snapshot != snapshot else "embedding_mismatch",
        )
    expected_corpus = corpus_fingerprint(chunks)
    if (
        retrieval.method != "dense" and retrieval.corpus_snapshot != expected_corpus
        or retrieval.corpus_snapshot is not None
        and retrieval.corpus_snapshot != expected_corpus
    ):
        raise CitationValidationError(
            "Retrieval corpus fingerprint differs from the authorized active sources",
            code="snapshot_mismatch",
        )

    retrieved: dict[str, PolicyChunk] = {}
    for hit in retrieval.hits:
        chunk_id = hit.chunk.metadata.chunk_id
        canonical = active.get(chunk_id)
        if canonical is None or hit.chunk != canonical:
            raise CitationValidationError("Retrieved passage differs from authorized source",
                                          code="retrieved_passage_mismatch")
        retrieved[chunk_id] = canonical

    unique: dict[tuple[str, str], PolicyChunk] = {}
    for reference in draft.citations:
        chunk = retrieved.get(reference.chunk_id)
        if chunk is None:
            raise CitationValidationError(
                "Citation does not refer to a retrieved passage",
                code="citation_outside_retrieved_context" if reference.chunk_id in active
                else "unknown_citation_id",
            )
        metadata = chunk.metadata
        comparisons: tuple[tuple[bool, CitationFailureCode], ...] = (
            (reference.snapshot == snapshot, "snapshot_mismatch"),
            (reference.document_id == metadata.document_id, "document_id_mismatch"),
            (reference.version == metadata.version, "document_version_mismatch"),
            (reference.page_number == metadata.page_number
             and reference.section_id == metadata.section_id, "page_or_section_mismatch"),
        )
        for matches, code in comparisons:
            if not matches:
                raise CitationValidationError("Citation provenance differs from retrieved metadata",
                                              code=code)
        if reference.quote not in chunk.text:
            raise CitationValidationError("Citation quote is not an exact retrieved substring",
                                          code="excerpt_mismatch")
        # Validate every claim before deduplication; invalid duplicates cannot hide.
        unique[(reference.chunk_id, reference.quote)] = chunk

    citations = tuple(
        ValidatedCitation(number=number, snapshot=snapshot, chunk=chunk, quote=key[1])
        for number, (key, chunk) in enumerate(sorted(unique.items()), start=1)
    )
    return StructuredAnswer(
        status=draft.status, text=draft.text, abstention_reason=draft.abstention_reason,
        error_code=draft.error_code, query=retrieval.query, snapshot=snapshot,
        embedding=embedding, retrieved_chunk_ids=tuple(sorted(retrieved)), citations=citations,
        retrieval_method=retrieval.method,
        corpus_snapshot=retrieval.corpus_snapshot,
        dense_snapshot=retrieval.dense_snapshot,
        sparse_snapshot=retrieval.sparse_snapshot,
        dense_embedding=retrieval.dense_embedding,
        sparse_embedding=retrieval.sparse_embedding,
        rrf_constant=retrieval.rrf_constant,
        reranking=retrieval.reranking,
        rewrite=retrieval.rewrite,
        retrieval_trace=tuple(
            RetrievalTrace(
                passage_id=hit.chunk.metadata.chunk_id,
                rank=hit.rank or rank,
                dense_rank=hit.dense_rank,
                sparse_rank=hit.sparse_rank,
                dense_score=hit.dense_score,
                sparse_score=hit.sparse_score,
                rrf_score=hit.rrf_score,
                pre_rerank_rank=hit.pre_rerank_rank,
                cross_encoder_score=hit.cross_encoder_score,
            )
            for rank, hit in enumerate(retrieval.hits, start=1)
        ),
    )
