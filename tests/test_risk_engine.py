import pytest

from core.risk_engine import calculate_risk_score, classify_score


def test_equal_indicator_values_return_same_score():
    result = calculate_risk_score({
        "flood_exposure": 50,
        "social_vulnerability": 50,
        "essential_services_need": 50,
    })
    assert result["score"] == 50.0


def test_prototype_weights_are_applied():
    result = calculate_risk_score({
        "flood_exposure": 80,
        "social_vulnerability": 60,
        "essential_services_need": 40,
    })
    assert result["score"] == 60.0


@pytest.mark.parametrize(
    ("score", "expected"),
    [(0, "Low"), (24.99, "Low"), (25, "Moderate"),
     (49.99, "Moderate"), (50, "High"), (74.99, "High"),
     (75, "Very High"), (100, "Very High")],
)
def test_classification_thresholds(score, expected):
    assert classify_score(score) == expected


def test_missing_indicator_is_rejected():
    with pytest.raises(ValueError, match="Insufficient data"):
        calculate_risk_score({"flood_exposure": 20, "social_vulnerability": 30})


def test_out_of_range_indicator_is_rejected():
    with pytest.raises(ValueError, match="between 0 and 100"):
        calculate_risk_score({
            "flood_exposure": 120,
            "social_vulnerability": 30,
            "essential_services_need": 20,
        })
