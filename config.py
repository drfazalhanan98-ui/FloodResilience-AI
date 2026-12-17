from pathlib import Path

APP_NAME = "FloodResilience AI"
APP_VERSION = "2.0.0"
APP_TAGLINE = "AI-powered disaster risk intelligence and community resilience decision support."
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SAMPLE_COMMUNITIES_FILE = DATA_DIR / "sample_communities.csv"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"


def get_groq_api_key() -> str | None:
    """Read the Groq key from Streamlit secrets or the local environment."""
    import os
    import streamlit as st
    try:
        secret_value = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret_value = ""
    return secret_value or os.getenv("GROQ_API_KEY")
