"""Prototype screening calculations; not a validated risk index."""

WEIGHTS = {
    "flood_exposure": 0.30,
    "social_vulnerability": 0.40,
    "essential_services_need": 0.30,
}


def classify_score(score: float) -> str:
    if not 0 <= score <= 100:
        raise ValueError("Screening score must be between 0 and 100.")
    if score >= 75:
        return "Very High"
    if score >= 50:
        return "High"
    if score >= 25:
        return "Moderate"
    return "Low"


def calculate_risk_score(indicators: dict[str, float]) -> dict:
    missing = [name for name in WEIGHTS if name not in indicators]
    if missing:
        raise ValueError("Insufficient data for screening score. Missing: " + ", ".join(missing))
    values = {}
    for name in WEIGHTS:
        try:
            value = float(indicators[name])
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be numeric.") from None
        if not 0 <= value <= 100:
            raise ValueError(f"{name} must be between 0 and 100.")
        values[name] = value
    score = round(sum(values[name] * WEIGHTS[name] for name in WEIGHTS), 2)
    return {
        "score": score,
        "classification": classify_score(score),
        "methodology": "Prototype Flood Screening Model v1.0",
    }
