import pandas as pd
import pytest

from core import data_service


def test_dashboard_data_includes_screening_results(monkeypatch):
    source = pd.DataFrame([{
        "community": "Test Community",
        "district": "Test District",
        "households": 100,
        "population": 500,
        "flood_exposure": 80,
        "social_vulnerability": 60,
        "essential_services_need": 40,
        "data_status": "Simulated Sample",
    }])
    monkeypatch.setattr(data_service, "load_community_data", lambda _path: source.copy())
    data_service.load_dashboard_data.clear()
    try:
        result = data_service.load_dashboard_data()
    finally:
        data_service.load_dashboard_data.clear()

    assert len(result) == 1
    assert result.loc[0, "screening_score"] == 60.0
    assert result.loc[0, "classification"] == "High"
    assert result.loc[0, "data_status"] == "Simulated Sample"
