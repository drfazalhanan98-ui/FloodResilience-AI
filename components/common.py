import streamlit as st
from config import APP_NAME, APP_VERSION


def page_header(title: str, description: str = "") -> None:
    st.title(f"🌊 {title}")
    if description:
        st.caption(description)
    st.caption(f"{APP_NAME} · v{APP_VERSION}")


def simulated_data_notice() -> None:
    st.info("Demonstration environment: all included community records are simulated sample data, not verified disaster statistics.")


def page_footer(note: str = "") -> None:
    if note:
        st.caption(note)
    st.divider()
    st.caption("Decision-support prototype · Human review required · No official warnings issued")
