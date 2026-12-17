import streamlit as st
from components.common import page_footer, page_header, simulated_data_notice
from core.data_service import load_dashboard_data

st.set_page_config(page_title="Geographic Intelligence | FloodResilience AI", page_icon="🗺️", layout="wide")
page_header("Geographic Intelligence", "District and community coverage overview")
simulated_data_notice()
try:
    data = load_dashboard_data()
except Exception as exc:
    st.error(f"Unable to load demonstration data: {exc}")
    st.stop()
a,b,c=st.columns(3)
a.metric("Communities in sample",len(data))
b.metric("Districts represented",data["district"].nunique())
c.metric("KP districts (coverage target)","35")
st.subheader("Current demonstration coverage")
st.dataframe(data.groupby("district",as_index=False).agg(communities=("community","count"),sample_households=("households","sum"),sample_population=("population","sum")),use_container_width=True,hide_index=True)
st.warning("Verified district boundaries and community coordinates are not yet integrated. No map is shown and no locations are inferred. Current sample data cover only the districts listed above.")
st.markdown("**GIS integration requirements:** authoritative boundary source and licence; documented CRS; validated community coordinates; provenance and verification status; explicit assessed/unassessed coverage.")
page_footer("Geographic mapping is planned; no spatial analysis is currently performed.")
