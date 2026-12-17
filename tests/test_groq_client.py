from types import SimpleNamespace

import pytest

from ai import groq_client


def test_missing_api_key_fails_before_client_creation(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "")

    def unexpected_client(**_kwargs):
        raise AssertionError("Groq client must not be created without an API key")

    monkeypatch.setattr(groq_client, "Groq", unexpected_client)
    with pytest.raises(RuntimeError, match="GROQ_API_KEY"):
        groq_client.ask_floodresilience_ai("Prepare a summary")


def test_successful_response_is_trimmed(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class FakeCompletions:
        @staticmethod
        def create(**kwargs):
            assert kwargs["model"] == groq_client.DEFAULT_GROQ_MODEL
            assert kwargs["messages"][1]["content"].endswith("Prepare a summary")
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="  Advisory response  "))])

    class FakeGroq:
        def __init__(self, api_key):
            assert api_key == "test-key"
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    assert groq_client.ask_floodresilience_ai("Prepare a summary") == "Advisory response"


def test_empty_ai_response_is_rejected(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class FakeCompletions:
        @staticmethod
        def create(**_kwargs):
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="   "))])

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    with pytest.raises(RuntimeError, match="empty response"):
        groq_client.ask_floodresilience_ai("Prepare a summary")
