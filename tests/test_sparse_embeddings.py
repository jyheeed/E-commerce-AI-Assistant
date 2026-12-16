"""Sparse-vector contracts and lazy FastEmbed behavior; no model downloads."""

import sys
from importlib.metadata import PackageNotFoundError
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings import sparse


@pytest.fixture
def sparse_encoder_factory(monkeypatch, tmp_path):
    versions = {
        "fastembed": "0.9.1",
        "mmh3": "5.3.2",
        "py-rust-stemmers": "0.1.8",
    }
    monkeypatch.setattr(sparse, "version", versions.__getitem__)
    model_dir = tmp_path / "bm25-model"
    model_dir.mkdir()
    (model_dir / "config.json").write_text("{}", encoding="utf-8")
    (model_dir / "english.txt").write_text("the\n", encoding="utf-8")
    model = SimpleNamespace(
        model=SimpleNamespace(_model_dir=model_dir),
        embed=Mock(return_value=[SimpleNamespace(indices=[8, 2], values=[0.5, 1.0])]),
        query_embed=Mock(
            return_value=[SimpleNamespace(indices=[8, 2], values=[1.0, 1.0])]
        ),
    )
    factory = Mock(return_value=model)
    monkeypatch.setitem(
        sys.modules, "fastembed", SimpleNamespace(SparseTextEmbedding=factory)
    )
    settings = Settings(_env_file=None, model_cache=tmp_path / "cache")
    return factory, model, model_dir, settings


def test_fastembed_is_lazy_local_and_uses_separate_query_encoding(sparse_encoder_factory):
    factory, model, _, settings = sparse_encoder_factory
    encoder = sparse.FastEmbedSparseEmbedder(settings)

    factory.assert_not_called()
    assert encoder.spec.fastembed_version == "0.9.1"
    assert encoder.spec.model_artifact_sha256 is None
    passages = encoder.encode_passages(["A policy passage"])
    query = encoder.encode_query("a policy question")

    assert passages[0].indices == (2, 8)
    assert passages[0].values == (1.0, 0.5)
    assert query.indices == (2, 8)
    assert factory.call_count == 1
    assert factory.call_args.kwargs["local_files_only"] is True
    assert factory.call_args.kwargs["cache_dir"] == str(settings.model_cache / "fastembed")
    assert model.embed.call_count == 1
    assert model.query_embed.call_count == 1
    assert len(encoder.spec.model_artifact_sha256) == 64


def test_model_files_change_the_sparse_contract(sparse_encoder_factory):
    factory, _, model_dir, settings = sparse_encoder_factory
    first = sparse.FastEmbedSparseEmbedder(settings)
    first.prepare()
    first_hash = first.spec.model_artifact_sha256
    (model_dir / "english.txt").write_text("a\n", encoding="utf-8")

    second = sparse.FastEmbedSparseEmbedder(settings)
    second.prepare()

    assert second.spec.model_artifact_sha256 != first_hash
    assert factory.call_count == 2


def test_download_requires_explicit_opt_in(sparse_encoder_factory):
    factory, _, _, settings = sparse_encoder_factory
    encoder = sparse.FastEmbedSparseEmbedder(settings, allow_download=True)
    encoder.encode_query("refund")

    assert factory.call_args.kwargs["local_files_only"] is False


def test_missing_local_model_is_reported_without_fallback(sparse_encoder_factory):
    factory, _, _, settings = sparse_encoder_factory
    factory.side_effect = RuntimeError("local model files are missing")
    encoder = sparse.FastEmbedSparseEmbedder(settings)

    with pytest.raises(RuntimeError, match="local model files are missing"):
        encoder.encode_query("refund")

    assert factory.call_args.kwargs["local_files_only"] is True


def test_missing_fastembed_dependency_has_install_guidance(monkeypatch):
    def missing_version(package):
        raise PackageNotFoundError(package)

    monkeypatch.setattr(sparse, "version", missing_version)
    with pytest.raises(RuntimeError, match=r"\.\[sparse\]"):
        sparse.FastEmbedSparseEmbedder(Settings(_env_file=None))


def test_unverified_fastembed_version_is_rejected(monkeypatch):
    versions = {
        "fastembed": "0.10.0",
        "mmh3": "5.3.2",
        "py-rust-stemmers": "0.1.8",
    }
    monkeypatch.setattr(sparse, "version", versions.__getitem__)

    with pytest.raises(RuntimeError, match="requires fastembed==0.9.1"):
        sparse.FastEmbedSparseEmbedder(Settings(_env_file=None))


@pytest.mark.parametrize(
    ("indices", "values"),
    [
        ((), ()),
        ((1, 1), (0.5, 0.5)),
        ((2, 1), (0.5, 0.5)),
        ((-1,), (1.0,)),
        ((0x100000000,), (1.0,)),
        ((1,), (0.0,)),
        ((1,), (float("inf"),)),
        ((1,), (3.5e38,)),
        ((1, 2), (1.0,)),
    ],
)
def test_sparse_vector_rejects_invalid_structure(indices, values):
    with pytest.raises(ValidationError):
        sparse.SparseEmbeddingVector(indices=indices, values=values)


def test_encoder_rejects_empty_inputs_without_loading_model(sparse_encoder_factory):
    factory, _, _, settings = sparse_encoder_factory
    encoder = sparse.FastEmbedSparseEmbedder(settings)

    with pytest.raises(ValueError, match="empty query"):
        encoder.encode_query("  ")
    with pytest.raises(ValueError, match="empty text"):
        encoder.encode_passages([""])
    factory.assert_not_called()


def test_sparse_vector_count_must_match_inputs():
    vector = sparse.SparseEmbeddingVector(indices=(1,), values=(1.0,))
    with pytest.raises(ValueError, match="count"):
        sparse.validate_sparse_vectors([vector], 2)
