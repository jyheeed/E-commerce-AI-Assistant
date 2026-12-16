"""Bounded rewriting with a fake LangChain model and explicit safe fallback."""

import pytest
from langchain_core.runnables import RunnableLambda

from ecommerce_assistant.config import Settings
from ecommerce_assistant.retrieval.rewriting import QueryRewriter


class FakeChat:
    def __init__(self, result):
        self.result = result
        self.calls = []

    def with_structured_output(self, schema, **kwargs):
        assert kwargs == {"method": "json_schema", "strict": True}

        def invoke(prompt):
            self.calls.append(prompt.to_messages())
            if isinstance(self.result, Exception):
                raise self.result
            return self.result

        return RunnableLambda(invoke)


@pytest.mark.parametrize(
    ("question", "focus"),
    [
        ("Quel est le délai après 14 jours, sauf défaut ?", "délai"),
        ("Refund after 2026-12-01, unless payment fails?", "Refund"),
    ],
)
def test_valid_rewrite_keeps_all_original_constraints(question, focus):
    chat = FakeChat({"focus": focus})
    rewriter = QueryRewriter(Settings(_env_file=None), chat_model=chat)
    trace = rewriter.rewrite(question, enabled=True)
    assert trace.status == "rewritten"
    assert trace.rewritten_query == question + "\n" + focus
    assert trace.original_query == question
    assert trace.model == "openai/gpt-oss-20b"
    assert trace.latency_ms >= 0 and trace.error is None
    assert len(chat.calls) == 1
    assert chat.calls[0][-1].content == question


@pytest.mark.parametrize("result", [
    {"focus": "refund within 90 days"}, {"focus": ""}, {"wrong": "schema"},
    RuntimeError("secret provider error"),
])
def test_invalid_or_failed_rewrite_falls_back_without_raw_errors(result):
    chat = FakeChat(result)
    trace = QueryRewriter(Settings(_env_file=None), chat_model=chat).rewrite(
        "When will my refund arrive?", enabled=True
    )
    assert trace.status == "fallback"
    assert trace.rewritten_query == trace.original_query
    assert trace.error in {"invalid_output", "provider_failure"}
    assert len(chat.calls) == 1
    assert "secret" not in trace.model_dump_json()


def test_disabled_rewrite_and_api_not_authorized_make_no_llm_calls():
    rewriter = QueryRewriter(Settings(_env_file=None))
    assert rewriter.rewrite("refund").status == "disabled"
    trace = rewriter.rewrite("refund", enabled=True)
    assert trace.status == "fallback"
    assert trace.error == "api_not_authorized"
    assert rewriter._chain is None


def test_unchanged_focus_and_request_length_limit():
    settings = Settings(_env_file=None)
    same = QueryRewriter(settings, chat_model=FakeChat({"focus": "refund"}))
    assert same.rewrite("refund", enabled=True).status == "unchanged"
    question = "refund " + "x" * 4089
    trace = QueryRewriter(settings, chat_model=FakeChat({"focus": "refund"})).rewrite(
        question, enabled=True
    )
    assert trace.status == "fallback"
    assert trace.rewritten_query == question
