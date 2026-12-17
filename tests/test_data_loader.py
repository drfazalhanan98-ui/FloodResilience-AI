import pandas as pd
import pytest

from core.data_loader import validate_community_data


def valid_data():
    return pd.DataFrame([{
        "community": "Example Community",
        "district": "Example District",
        "households": 100,
        "population": 500,
        "flood_exposure": 60,
        "social_vulnerability": 50,
        "essential_services_need": 40,
        "data_status": "Simulated Sample",
    }])


def test_valid_community_data_passes():
    validate_community_data(valid_data())


def test_missing_column_is_rejected():
    data = valid_data().drop(columns=["district"])
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_community_data(data)


def test_missing_indicator_is_rejected():
    data = valid_data()
    data.loc[0, "flood_exposure"] = None
    with pytest.raises(ValueError, match="missing"):
        validate_community_data(data)
