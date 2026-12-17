from pathlib import Path
import ast

ROOT = Path(__file__).resolve().parents[1]


def test_expected_streamlit_pages_exist():
    expected = ["01_Geographic_Intelligence.py", "02_Risk_Assessment.py", "03_AI_Resilience_Advisor.py", "04_Data_Explorer.py", "05_Methodology.py"]
    for filename in expected:
        assert (ROOT / "pages" / filename).is_file()


def test_application_python_files_compile():
    paths = [ROOT / "app.py"] + list((ROOT / "pages").glob("*.py")) + list((ROOT / "components").glob("*.py")) + list((ROOT / "core").glob("*.py")) + list((ROOT / "ai").glob("*.py"))
    assert paths
    for path in paths:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
