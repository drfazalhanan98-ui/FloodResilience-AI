"""FloodResilience AI v2.0 — executive dashboard entry point."""
import plotly.express as px
import streamlit as st

from components.common import page_footer, page_header, simulated_data_notice
from core.data_service import load_dashboard_data

st.set_page_config(page_title="FloodResilience AI", page_icon="🌊", layout="wide")
page_header("FloodResilience AI", "AI-powered disaster risk intelligence and community resilience planning")
simulated_data_notice()

try:
    data = load_dashboard_data()
except Exception as exc:
    st.error(f"Unable to load the demonstration dataset: {exc}")
    st.stop()

st.subheader("Executive Intelligence Dashboard")
a, b, c = st.columns(3)
a.metric("Sample communities", len(data))
b.metric("Districts represented", data["district"].nunique())
c.metric("High / Very High screening results", int(data["classification"].isin(["High", "Very High"]).sum()))

left, right = st.columns(2)
with left:
    chart = px.bar(data.sort_values("screening_score", ascending=False), x="community",
                   y="screening_score", color="classification",
                   title="Preliminary community screening scores", range_y=[0, 100])
    st.plotly_chart(chart, use_container_width=True)
with right:
    distribution = data["classification"].value_counts().rename_axis("Classification").reset_index(name="Communities")
    chart = px.pie(distribution, names="Classification", values="Communities",
                   title="Screening classification distribution", hole=0.45)
    st.plotly_chart(chart, use_container_width=True)

st.subheader("Community screening overview")
st.dataframe(data[["community", "district", "screening_score", "classification", "data_status"]]
             .sort_values("screening_score", ascending=False),
             use_container_width=True, hide_index=True)
st.warning("The score is a provisional prototype screening measure, not a validated risk index or probability of flooding. All records currently shown are simulated sample data.")
st.markdown("### Application modules")
st.markdown("Use page navigation for **Geographic Intelligence**, **Risk Assessment**, **AI Resilience Advisor**, **Data Explorer**, and **Methodology**. Geographic mapping is not active until verified boundary and coordinate datasets are integrated.")
page_footer("Prototype demonstration only. Not an official warning or emergency-response system.")
