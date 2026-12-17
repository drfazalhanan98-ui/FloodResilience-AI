"""Shared cached data preparation."""
import pandas as pd
import streamlit as st
from config import SAMPLE_COMMUNITIES_FILE
from core.data_loader import load_community_data
from core.risk_engine import calculate_risk_score

@st.cache_data
def load_dashboard_data() -> pd.DataFrame:
    data = load_community_data(str(SAMPLE_COMMUNITIES_FILE))
    scores = []
    for _, row in data.iterrows():
        result = calculate_risk_score({"flood_exposure": row["flood_exposure"], "social_vulnerability": row["social_vulnerability"], "essential_services_need": row["essential_services_need"]})
        scores.append({"community": row["community"], "district": row["district"], "screening_score": result["score"], "classification": result["classification"]})
    return data.merge(pd.DataFrame(scores), on=["community", "district"], how="left")
