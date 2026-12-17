import streamlit as st
from config import APP_NAME, APP_VERSION, APP_BUILD_ID, get_runtime_git_sha


def page_header(title: str, description: str = "") -> None:
    st.title(f"🌊 {title}")
    if description:
        st.caption(description)
    commit = get_runtime_git_sha() or "not exposed by hosting environment"
    st.caption(f"{APP_NAME} · v{APP_VERSION} · Build {APP_BUILD_ID} · Commit {commit}")


def simulated_data_notice() -> None:
    st.info("Demonstration environment: all included community records are simulated sample data, not verified disaster statistics.")


def page_footer(note: str = "") -> None:
    if note:
        st.caption(note)
    st.divider()
    st.caption("Decision-support prototype · Human review required · No official warnings issued")
