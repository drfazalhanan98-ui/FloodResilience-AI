import streamlit as st
from ai.groq_client import ask_floodresilience_ai
from components.common import page_footer,page_header,simulated_data_notice
from core.data_service import load_dashboard_data

st.set_page_config(page_title="AI Resilience Advisor | FloodResilience AI",page_icon="🤖",layout="wide")
page_header("AI Resilience Advisor","AI-assisted interpretation of a selected demonstration profile")
simulated_data_notice()
try:
    data=load_dashboard_data()
except Exception as exc:
    st.error(f"Unable to load demonstration data: {exc}")
    st.stop()
selected=st.selectbox("Community",data["community"].tolist())
record=data.loc[data["community"]==selected].iloc[0]
context=(f"Community: {record['community']}\nDistrict: {record['district']}\nData status: {record['data_status']}\nPreliminary screening score: {record['screening_score']}\nClassification: {record['classification']}\nFlood exposure assessment score: {record['flood_exposure']}\nSocial vulnerability assessment score: {record['social_vulnerability']}\nEssential-service need assessment score: {record['essential_services_need']}\nAll supplied community records are simulated demonstration data.")
task=st.text_area("Analysis request",value="Interpret this preliminary screening profile. Identify the main assessment dimensions, explain limitations, and suggest practical resilience-planning priorities.",height=140)
if st.button("Generate AI analysis",type="primary"):
    with st.spinner("Generating analysis with the configured Groq model..."):
        try:
            st.markdown(ask_floodresilience_ai(task,context=context))
            st.caption("AI-generated advisory output. Verify recommendations against local evidence and expert judgement.")
        except Exception as exc:
            st.error(f"AI service unavailable: {exc}")
st.info("This advisor is not an official forecasting, warning, evacuation or emergency-dispatch system.")
page_footer("AI output is advisory and requires human review.")
