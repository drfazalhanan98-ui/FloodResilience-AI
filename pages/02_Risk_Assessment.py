import plotly.express as px
import streamlit as st
from components.common import page_footer,page_header,simulated_data_notice
from core.data_service import load_dashboard_data

st.set_page_config(page_title="Risk Assessment | FloodResilience AI",page_icon="📊",layout="wide")
page_header("Risk Assessment","Preliminary community screening using the documented prototype method")
simulated_data_notice()
try:
    data=load_dashboard_data()
except Exception as exc:
    st.error(f"Unable to load demonstration data: {exc}")
    st.stop()
districts=["All districts"]+sorted(data["district"].unique().tolist())
district=st.selectbox("District",districts)
filtered=data if district=="All districts" else data[data["district"]==district]
selected=st.selectbox("Community",filtered["community"].tolist())
record=filtered.loc[filtered["community"]==selected].iloc[0]
a,b,c=st.columns(3)
a.metric("Screening score",f"{record['screening_score']:.1f}/100")
b.metric("Classification",record["classification"])
c.metric("Data status",record["data_status"])
profile={"Assessment dimension":["Flood exposure","Social vulnerability","Essential-service need"],"Assessment score":[record["flood_exposure"],record["social_vulnerability"],record["essential_services_need"]]}
st.plotly_chart(px.bar(profile,x="Assessment dimension",y="Assessment score",range_y=[0,100],title=f"Assessment profile — {selected}"),use_container_width=True)
st.dataframe(filtered[["community","district","screening_score","classification","data_status"]].sort_values("screening_score",ascending=False),use_container_width=True,hide_index=True)
st.warning("Scores are provisional assessment scores, not flood probabilities, affected-household percentages or validated official classifications. Sample values are simulated.")
page_footer("The risk engine is authoritative for prototype scores; AI does not recalculate them.")
