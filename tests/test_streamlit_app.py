"""Streamlit integration smoke tests for the dashboard and page modules."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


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
    """Verify the risk page renders its key interactive controls."""
    page = ROOT / "pages" / "02_Risk_Assessment.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()

    assert not at.exception
    assert len(at.selectbox) >= 2
    assert at.selectbox[0].label == "District"
    assert at.selectbox[1].label == "Community"


def test_data_explorer_page_exposes_filter_and_search_controls():
    """Verify the data explorer's core filtering controls are available."""
    page = ROOT / "pages" / "04_Data_Explorer.py"
    at = AppTest.from_file(str(page), default_timeout=20).run()

    assert not at.exception
    assert any(widget.label == "Filter by district" for widget in at.selectbox)
    assert any(widget.label == "Search community" for widget in at.text_input)
