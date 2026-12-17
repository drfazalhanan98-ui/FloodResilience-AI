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


def test_five_intervention_request_is_retried_when_sections_are_missing(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")
    outputs = [
        "## Five interventions\\nNo intervention details were provided.",
        "\\n".join(f"### Intervention {i}: Plan {i}\\nDetails." for i in range(1, 6)),
    ]

    class FakeCompletions:
        calls = 0

        @classmethod
        def create(cls, **kwargs):
            cls.calls += 1
            if cls.calls == 2:
                assert "OUTPUT-COMPLETENESS CORRECTION" in kwargs["messages"][1]["content"]
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=outputs[cls.calls - 1]))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    result = groq_client.ask_floodresilience_ai(
        "Prepare exactly five practical flood-resilience interventions."
    )
    assert groq_client.has_five_intervention_sections(result)
    assert FakeCompletions.calls == 2


def test_five_intervention_request_fails_closed_after_unsuccessful_retry(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class FakeCompletions:
        @staticmethod
        def create(**_kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="No complete interventions."))]
            )

    class FakeGroq:
        def __init__(self, **_kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(groq_client, "Groq", FakeGroq)
    with pytest.raises(RuntimeError, match="all five required intervention sections"):
        groq_client.ask_floodresilience_ai(
            "Prepare exactly five practical flood-resilience interventions."
        )


def test_intervention_heading_validator_requires_exact_order():
    valid = "\\n".join(f"### Intervention {i}: Plan {i}" for i in range(1, 6))
    invalid = "\\n".join(f"### Intervention {i}: Plan {i}" for i in [1, 2, 2, 4, 5])
    assert groq_client.has_five_intervention_sections(valid)
    assert not groq_client.has_five_intervention_sections(invalid)
