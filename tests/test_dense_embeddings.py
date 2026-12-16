"""Lazy-loading and token-limit behavior without importing Torch or downloading models."""

import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from ecommerce_assistant.config import Settings
from ecommerce_assistant.embeddings import dense


@pytest.fixture
def encoder_factory(monkeypatch):
    """Provide a lightweight replacement for the optional inference runtime."""
    monkeypatch.setattr(dense, "version", lambda package: "test-version")
    model = Mock()
    model.get_embedding_dimension.return_value = 3
    model.max_seq_length = 256
    model.tokenizer.return_value = {"input_ids": [[1, 2, 3]]}
    model.encode.return_value = SimpleNamespace(tolist=lambda: [[1.0, 0.0, 0.0]])
    factory = Mock(return_value=model)
    monkeypatch.setitem(sys.modules, "sentence_transformers", SimpleNamespace(
        SentenceTransformer=factory
    ))
    return factory, model


def test_model_is_lazy_local_and_reused(encoder_factory):
    factory, model = encoder_factory
    embedder = dense.SentenceTransformerEmbedder(Settings(_env_file=None, dense_dimension=3))
    factory.assert_not_called()
    assert embedder.encode([]) == []
    factory.assert_not_called()
    assert embedder.encode(["return policy"]) == [[1.0, 0.0, 0.0]]
    embedder.encode(["refund policy"])
    assert factory.call_count == 1
    assert model.encode.call_count == 2
    assert embedder.spec.transformers_version == "test-version"
    assert embedder.spec.tokenizers_version == "test-version"
    assert factory.call_args.kwargs["local_files_only"] is True
    assert factory.call_args.kwargs["trust_remote_code"] is False
    assert factory.call_args.kwargs["revision"] == embedder.spec.revision


def test_oversized_passage_is_not_silently_truncated(encoder_factory):
    _, model = encoder_factory
    embedder = dense.SentenceTransformerEmbedder(Settings(_env_file=None, dense_dimension=3))
    model.tokenizer.return_value = {"input_ids": [[1] * 257]}
    with pytest.raises(ValueError, match="token limit"):
        embedder.encode(["A passage beyond the model limit"])
    model.encode.assert_not_called()


def test_actual_model_dimension_must_match_configuration(encoder_factory):
    embedder = dense.SentenceTransformerEmbedder(Settings(_env_file=None, dense_dimension=384))
    with pytest.raises(ValueError, match="dimension"):
        embedder.encode(["return policy"])


def test_download_requires_explicit_opt_in(encoder_factory):
    factory, _ = encoder_factory
    embedder = dense.SentenceTransformerEmbedder(
        Settings(_env_file=None, dense_dimension=3), allow_download=True
    )
    embedder.encode(["return policy"])
    assert factory.call_args.kwargs["local_files_only"] is False
