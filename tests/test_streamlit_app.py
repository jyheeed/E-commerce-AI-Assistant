"""Streamlit application pages using actual local files and real SQL/MCP aggregates."""

from pathlib import Path

from streamlit.testing.v1 import AppTest
from test_olist_data import raw_dataset as raw_dataset
from test_secure_sql import sql_database as sql_database

from ecommerce_assistant.config import Settings


def test_all_pages_load_and_real_analytics(sql_database, monkeypatch):
    def configured_settings(**options):
        return Settings(_env_file=None, sqlite_path=sql_database, **options)

    monkeypatch.setattr("ecommerce_assistant.ui.app.Settings", configured_settings)
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py", default_timeout=45
    ).run()
    assert not app.exception
    for page in (
        "Document Explorer",
        "Agent Monitoring",
        "Evaluation Dashboard",
        "Business Analytics",
    ):
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception
    assert app.dataframe
    assert app.metric
    assert all(metric.value != "Non ?valu?" for metric in app.metric)


def test_chat_preserves_public_answers_without_polluting_model_history(sql_database, monkeypatch):
    from ecommerce_assistant.agents.models import AgentAnswer

    histories = []

    def configured_settings(**options):
        return Settings(_env_file=None, sqlite_path=sql_database, **options)

    async def answer(self, question, history):
        histories.append(history)
        return AgentAnswer(
            question=question,
            route="OUT_OF_SCOPE",
            status="clarification",
            text="Please ask about the available data.",
            mode="offline_extractive",
        )

    monkeypatch.setattr("ecommerce_assistant.ui.app.Settings", configured_settings)
    monkeypatch.setattr("ecommerce_assistant.ui.app.AgentRuntime.answer", answer)
    app = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py", default_timeout=45
    ).run()
    app.chat_input[0].set_value("First question").run()
    app.chat_input[0].set_value("Second question").run()
    assert not app.exception
    assert len(histories[1]) == 2
    assert all(set(message) == {"role", "content"} for message in histories[1])
    assert app.session_state.messages[1]["answer"].status == "clarification"
