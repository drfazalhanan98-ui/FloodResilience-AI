"""Data loading and validation helpers."""

import pandas as pd

REQUIRED_COLUMNS = {
    "community", "district", "households", "population",
    "flood_exposure", "social_vulnerability",
    "essential_services_need", "data_status",
}


def validate_community_data(data: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    if data["community"].isna().any() or data["district"].isna().any():
        raise ValueError("Community and district names cannot be blank.")
    if data["community"].duplicated().any():
        raise ValueError("Community names must be unique in this demonstration dataset.")
    for column in ("households", "population", "flood_exposure", "social_vulnerability", "essential_services_need"):
        values = pd.to_numeric(data[column], errors="coerce")
        if values.isna().any() or (values < 0).any():
            raise ValueError(f"{column} contains missing, non-numeric, or negative values.")
    for column in ("flood_exposure", "social_vulnerability", "essential_services_need"):
        values = pd.to_numeric(data[column], errors="coerce")
        if not values.between(0, 100).all():
            raise ValueError(f"{column} must contain assessment scores from 0 to 100.")


def load_community_data(path: str) -> pd.DataFrame:
    data = pd.read_csv(path)
    validate_community_data(data)
    numeric_columns = [
        "households", "population", "flood_exposure",
        "social_vulnerability", "essential_services_need",
    ]
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="raise")
    return data
