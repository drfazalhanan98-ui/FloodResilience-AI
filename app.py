"""FloodResilience AI v2.0 — initial Streamlit application."""

import pandas as pd
import plotly.express as px
import streamlit as st

from ai.groq_client import ask_floodresilience_ai
from config import APP_NAME, APP_TAGLINE, APP_VERSION, SAMPLE_COMMUNITIES_FILE
from core.data_loader import load_community_data
from core.risk_engine import calculate_risk_score

st.set_page_config(page_title=f"{APP_NAME} | v{APP_VERSION}", page_icon="🌊", layout="wide")
st.title("🌊 FloodResilience AI")
st.caption(APP_TAGLINE)
st.info("Demonstration environment: included community records are simulated sample data, not verified disaster statistics.")


@st.cache_data
def get_data() -> pd.DataFrame:
    return load_community_data(str(SAMPLE_COMMUNITIES_FILE))


try:
    data = get_data()
except Exception as exc:
    st.error(f"Unable to load the demonstration dataset: {exc}")
    st.stop()

score_rows = []
for _, row in data.iterrows():
    result = calculate_risk_score({
        "flood_exposure": row["flood_exposure"],
        "social_vulnerability": row["social_vulnerability"],
        "essential_services_need": row["essential_services_need"],
    })
    score_rows.append({
        "community": row["community"],
        "district": row["district"],
        "screening_score": result["score"],
        "classification": result["classification"],
    })
results = pd.DataFrame(score_rows)
view = data.merge(results, on=["community", "district"], how="left")

st.sidebar.header("Navigation")
section = st.sidebar.radio("Select a module", [
    "Executive Dashboard", "Community Assessment", "Risk Methodology",
    "AI Resilience Advisor", "Data Explorer", "About",
])
st.sidebar.caption(f"Version {APP_VERSION}")

if section == "Executive Dashboard":
    st.subheader("Executive Intelligence Dashboard")
    c1, c2, c3 = st.columns(3)
    c1.metric("Sample communities", len(view))
    c2.metric("Districts represented", view["district"].nunique())
    c3.metric("High / Very High screening results", int(view["classification"].isin(["High", "Very High"]).sum()))
    left, right = st.columns(2)
    with left:
        chart = px.bar(view.sort_values("screening_score", ascending=False), x="community", y="screening_score", color="classification", title="Preliminary community screening scores", range_y=[0, 100])
        st.plotly_chart(chart, use_container_width=True)
    with right:
        distribution = view["classification"].value_counts().rename_axis("Classification").reset_index(name="Communities")
        chart = px.pie(distribution, names="Classification", values="Communities", title="Screening classification distribution", hole=0.45)
        st.plotly_chart(chart, use_container_width=True)
    st.subheader("Community screening overview")
    st.dataframe(view[["community", "district", "screening_score", "classification", "data_status"]].sort_values("screening_score", ascending=False), use_container_width=True, hide_index=True)
    st.caption("The score is a provisional prototype screening measure. It is not a validated risk index or a probability of flooding.")

elif section == "Community Assessment":
    st.subheader("Community Assessment")
    selected = st.selectbox("Select community", view["community"].tolist())
    record = view.loc[view["community"] == selected].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("District", record["district"])
    c2.metric("Households (sample)", f"{int(record['households']):,}")
    c3.metric("Population (sample)", f"{int(record['population']):,}")
    st.metric("Preliminary screening score", f"{record['screening_score']:.2f} / 100", record["classification"])
    indicators = pd.DataFrame({
        "Indicator": ["Flood exposure assessment", "Social vulnerability assessment", "Essential-service need assessment"],
        "Score": [record["flood_exposure"], record["social_vulnerability"], record["essential_services_need"]],
    })
    st.plotly_chart(px.bar(indicators, x="Indicator", y="Score", range_y=[0, 100], title="Assessment indicator profile"), use_container_width=True)
    st.warning("These are simulated demonstration records. Household and population figures are not verified community statistics.")

elif section == "Risk Methodology":
    st.subheader("Risk Assessment Methodology")
    st.markdown("""
    **Prototype Flood Screening Score**

    0.30 × Flood Exposure + 0.40 × Social Vulnerability + 0.30 × Essential-Service Need

    | Classification | Threshold |
    |---|---:|
    | Low | 0–24.99 |
    | Moderate | 25–49.99 |
    | High | 50–74.99 |
    | Very High | 75–100 |

    These weights and thresholds are provisional design assumptions. They require expert review, empirical validation and sensitivity analysis. The score is not a disaster probability or an official risk index.
    """)

elif section == "AI Resilience Advisor":
    st.subheader("Groq-Powered AI Resilience Advisor")
    selected = st.selectbox("Choose a community for analysis", view["community"].tolist(), key="ai_community")
    record = view.loc[view["community"] == selected].iloc[0]
    context = (
        f"Community: {record['community']}\\nDistrict: {record['district']}\\n"
        f"Data status: {record['data_status']}\\n"
        f"Preliminary screening score: {record['screening_score']}\\n"
        f"Classification: {record['classification']}\\n"
        f"Flood exposure assessment score: {record['flood_exposure']}\\n"
        f"Social vulnerability assessment score: {record['social_vulnerability']}\\n"
        f"Essential-service need assessment score: {record['essential_services_need']}\\n"
        "All supplied community records are simulated demonstration data."
    )
    task = st.text_area("What would you like the AI to examine?", value="Interpret this preliminary screening profile. Identify the main assessment dimensions, explain limitations, and suggest practical resilience-planning priorities.", height=130)
    if st.button("Generate AI analysis", type="primary"):
        with st.spinner("Generating evidence-conscious analysis..."):
            try:
                st.markdown(ask_floodresilience_ai(task, context=context))
                st.caption("AI-generated advisory output. Human review required.")
            except Exception as exc:
                st.error(f"AI service unavailable: {exc}")

elif section == "Data Explorer":
    st.subheader("Demonstration Data Explorer")
    districts = ["All"] + sorted(view["district"].unique().tolist())
    selected_district = st.selectbox("Filter by district", districts)
    filtered = view if selected_district == "All" else view[view["district"] == selected_district]
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.caption("All records in this initial dataset are simulated. This dataset does not establish coverage of all districts in Khyber Pakhtunkhwa.")

else:
    st.subheader("About FloodResilience AI")
    st.markdown("""
    FloodResilience AI is a developing multi-hazard disaster-risk intelligence and community resilience decision-support platform.

    **Initial demonstration:** Flood resilience in Khyber Pakhtunkhwa, Pakistan.

    **Technology:** Python, Streamlit, Pandas, Plotly and Groq API.

    **Development status:** Initial v2.0 foundation. Geographic intelligence, expanded assessment modules, reporting and institutional workflows are planned for subsequent development.
    """)
