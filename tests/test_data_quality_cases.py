import pandas as pd
import pytest

from core.data_loader import validate_community_data


def sample_data():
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


@pytest.mark.parametrize("column", ["households", "population"])
def test_negative_population_counts_are_rejected(column):
    data = sample_data()
    data.loc[0, column] = -1
    with pytest.raises(ValueError, match="negative"):
        validate_community_data(data)


@pytest.mark.parametrize(
    ("column", "value"),
    [("flood_exposure", 101), ("social_vulnerability", -0.1),
     ("essential_services_need", 150)],
)
def test_assessment_scores_outside_range_are_rejected(column, value):
    data = sample_data()
    data[column] = data[column].astype(object)
    data.loc[0, column] = value
    with pytest.raises(ValueError, match="negative values|from 0 to 100"):
        validate_community_data(data)


def test_duplicate_community_names_are_rejected():
    data = pd.concat([sample_data(), sample_data()], ignore_index=True)
    with pytest.raises(ValueError, match="unique"):
        validate_community_data(data)


def test_non_numeric_indicator_is_rejected():
    data = sample_data()
    data["flood_exposure"] = data["flood_exposure"].astype(object)
    data.loc[0, "flood_exposure"] = "unknown"
    with pytest.raises(ValueError, match="non-numeric"):
        validate_community_data(data)
