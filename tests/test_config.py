"""Offline tests for configuration errors and credential handling."""

import pytest
from pydantic import ValidationError

from ecommerce_assistant.config import Settings


@pytest.fixture(autouse=True)
def clean_settings_environment(monkeypatch):
    """Prevent local environment values from affecting deterministic tests."""
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)


def test_defaults_need_no_credentials_or_services():
    settings = Settings(_env_file=None)
    assert settings.groq_api_key is None
    assert not settings.sqlite_path.is_absolute()


def test_environment_overrides_dotenv(tmp_path, monkeypatch):
    dotenv = tmp_path / ".env"
    dotenv.write_text("GROQ_MODEL=file-model\nRETRIEVAL_K=3\n", encoding="utf-8")
    monkeypatch.setenv("GROQ_MODEL", "environment-model")
    settings = Settings(_env_file=dotenv)
    assert settings.groq_model == "environment-model"
    assert settings.retrieval_k == 3


@pytest.mark.parametrize("overrides", [
    {"chunk_size": 100, "chunk_overlap": 100},
    {"chunk_overlap": -1},
    {"retrieval_k": 0},
    {"sql_timeout_seconds": 0},
    {"sql_max_rows": 0},
    {"qdrant_url": "not-a-url"},
    {"groq_temperature": 3},
    {"chunk_separators": ("\n",)},
    {"dense_model_revision": "main"},
    {"dense_dimension": 0},
])
def test_invalid_configuration_is_rejected(overrides):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **overrides)


def test_secret_is_hidden_in_representations():
    settings = Settings(_env_file=None, groq_api_key="test-only-placeholder")
    assert "test-only-placeholder" not in repr(settings)
    assert "test-only-placeholder" not in settings.model_dump_json()
