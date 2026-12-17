"""Streamlit integration tests for rendering, filtering, and AI interactions."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ai import groq_client


ROOT = Path(__file__).resolve().parents[1]
APP_FILES = [
    ROOT / "app.py",
    ROOT / "pages" / "01_Geographic_Intelligence.py",
    ROOT / "pages" / "02_Risk_Assessment.py",
    ROOT / "pages" / "03_AI_Resilience_Advisor.py",
    ROOT / "pages" / "04_Data_Explorer.py",
    ROOT / "pages" / "05_Methodology.py",
]


@pytest.mark.parametrize("app_file", APP_FILES, ids=lambda path: path.name)
def test_streamlit_app_and_each_page_render_without_exceptions(app_file):
    """Run each Streamlit entry point and catch import/render-time failures."""
    at = AppTest.from_file(str(app_file), default_timeout=20).run()
    assert not at.exception, (
        f"{app_file.name} raised an exception: "
        + "; ".join(str(error.message) for error in at.exception)
    )


def test_risk_assessment_page_exposes_district_and_community_selectors():
    page = ROOT / "pages" / "02_Risk_Assessment.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    assert not at.exception
    assert at.selectbox[0].label == "District"
    assert at.selectbox[1].label == "Community"


def test_risk_assessment_district_selection_updates_community_options():
    """Selecting a district must restrict the available communities."""
    page = ROOT / "pages" / "02_Risk_Assessment.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    at.selectbox[0].set_value("Nowshera").run()
    assert not at.exception
    assert at.selectbox[1].options == ["Community C", "Community D"]


def test_risk_assessment_community_selection_updates_screening_result():
    """The selected community's score and classification must be displayed."""
    page = ROOT / "pages" / "02_Risk_Assessment.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    at.selectbox[0].set_value("Nowshera").run()
    at.selectbox[1].set_value("Community C").run()
    assert not at.exception
    metric_values = [metric.value for metric in at.metric]
    assert "84.0/100" in metric_values
    assert "Very High" in metric_values


def test_data_explorer_district_filter_reduces_records():
    """District selection must limit the displayed dataset."""
    page = ROOT / "pages" / "04_Data_Explorer.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    at.selectbox[0].set_value("Nowshera").run()
    assert not at.exception
    assert at.metric[0].value == "2"


def test_data_explorer_search_is_case_insensitive_and_filters_records():
    """Searching by community name should return matching records only."""
    page = ROOT / "pages" / "04_Data_Explorer.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    at.text_input[0].set_value("community c").run()
    assert not at.exception
    assert at.metric[0].value == "1"
    displayed = at.dataframe[0].value
    assert displayed["community"].tolist() == ["Community C"]


def test_data_explorer_combines_district_and_search_filters():
    """District and text filters should work together."""
    page = ROOT / "pages" / "04_Data_Explorer.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    at.selectbox[0].set_value("Nowshera").run()
    at.text_input[0].set_value("Community D").run()
    assert not at.exception
    assert at.metric[0].value == "1"
    displayed = at.dataframe[0].value
    assert displayed["community"].tolist() == ["Community D"]


def test_ai_advisor_displays_mocked_groq_response(monkeypatch):
    """The AI page should display a successful response from its service layer."""
    def fake_response(prompt, context="", model=None):
        assert "exactly five practical flood-preparedness" in prompt
        assert "simulated demonstration data" in context
        assert "Prototype category thresholds" in context
        return "Mock resilience analysis for integration testing."

    monkeypatch.setattr(groq_client, "ask_floodresilience_ai", fake_response)
    page = ROOT / "pages" / "03_AI_Resilience_Advisor.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    assert any("not percentages" in item.value for item in at.info)
    at.button[0].click().run()

    assert not at.exception
    assert any(
        "Mock resilience analysis for integration testing." in element.value
        for element in at.markdown
    )


def test_ai_advisor_shows_clear_error_when_groq_service_fails(monkeypatch):
    """A Groq failure should be shown to the user without crashing the page."""
    def fake_failure(prompt, context="", model=None):
        raise RuntimeError("Test service unavailable")

    monkeypatch.setattr(groq_client, "ask_floodresilience_ai", fake_failure)
    page = ROOT / "pages" / "03_AI_Resilience_Advisor.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()
    at.button[0].click().run()

    assert not at.exception
    assert any("AI service unavailable" in element.value for element in at.error)


def test_ai_master_instruction_contains_evidence_and_probability_safeguards():
    from ai.master_system_instruction import MASTER_SYSTEM_INSTRUCTION

    assert "not a disaster probability" in MASTER_SYSTEM_INSTRUCTION
    assert "Never fabricate citations" in MASTER_SYSTEM_INSTRUCTION
    assert "exactly the requested number" in MASTER_SYSTEM_INSTRUCTION
    assert "potential responsible stakeholder roles" in MASTER_SYSTEM_INSTRUCTION


def test_groq_client_rejects_blank_prompt_before_api_call(monkeypatch):
    monkeypatch.setattr(groq_client, "get_groq_api_key", lambda: "test-key")

    class UnexpectedGroq:
        def __init__(self, **kwargs):
            raise AssertionError("Groq client must not be created for a blank prompt")

    monkeypatch.setattr(groq_client, "Groq", UnexpectedGroq)
    with pytest.raises(ValueError, match="planning question"):
        groq_client.ask_floodresilience_ai("   ")
