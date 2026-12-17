import streamlit as st

from ai.groq_client import ask_floodresilience_ai
from components.common import page_footer, page_header, simulated_data_notice
from core.data_service import load_dashboard_data

st.set_page_config(
    page_title="AI Resilience Advisor | FloodResilience AI",
    page_icon="🤖",
    layout="wide",
)

page_header(
    "AI Resilience Advisor",
    "Structured, AI-assisted interpretation and community resilience planning",
)
simulated_data_notice()

try:
    data = load_dashboard_data()
except Exception as exc:
    st.error(f"Unable to load demonstration data: {exc}")
    st.stop()

selected = st.selectbox("Select a community profile", data["community"].tolist())
record = data.loc[data["community"] == selected].iloc[0]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Preliminary screening score", f"{record['screening_score']:.1f}/100")
col2.metric("Screening category", str(record["classification"]))
col3.metric("Flood exposure assessment", f"{record['flood_exposure']}/100")
col4.metric("Social vulnerability assessment", f"{record['social_vulnerability']}/100")

st.info(
    "Interpretation safeguard: these are prototype assessment scores. "
    "They are not percentages, probabilities or forecasts of flooding, "
    "verified impact estimates, or official risk classifications."
)

context = (
    f"Community: {record['community']}\n"
    f"District: {record['district']}\n"
    f"Data status: {record['data_status']}\n"
    f"Preliminary screening score: {record['screening_score']} out of 100\n"
    f"Prototype screening category: {record['classification']}\n"
    f"Flood exposure assessment score: {record['flood_exposure']} out of 100\n"
    f"Social vulnerability assessment score: {record['social_vulnerability']} out of 100\n"
    f"Essential-service need assessment score: {record['essential_services_need']} out of 100\n"
    "Prototype calculation: 30% flood exposure + 40% social vulnerability "
    "+ 30% essential-service need.\n"
    "Prototype category thresholds: Very High >= 75; High >= 50; "
    "Moderate >= 25; Low < 25.\n"
    "All supplied community records are simulated demonstration data. "
    "No field survey, verified local observations, source documents, "
    "or validated administrative/community profile were supplied.\n"
    "No live rainfall, river-gauge, forecast, sensor, official alert, "
    "or emergency-response feeds are connected to this prototype.\n"
    "No operational early-warning service, evacuation route, shelter, "
    "or engineering assessment is represented in this application."
)

default_task = (
    "Interpret the selected community's preliminary screening profile and develop "
    "exactly five practical flood-preparedness and community-resilience planning "
    "interventions. For each intervention provide: objective and rationale; "
    "priority groups or assets; practical steps; potential responsible stakeholder "
    "roles; indicative planning timeframe; resources or data needed; and measurable "
    "monitoring indicators. For every indicator specify baseline (or state 'to be "
    "established'), target-setting approach, measurement method, and monitoring "
    "frequency. Include key safeguards and dependencies. Do not describe scores "
    "as probabilities or likelihoods of flooding. Do not present proposed community "
    "communication as an existing or live early-warning service. Do not recommend "
    "DIY barriers, berms, embankments, channel works, or other structural measures; "
    "if a structural option is discussed, make qualified engineering assessment, "
    "authority approval, and downstream-impact assessment mandatory. Do not invent "
    "local facts, budgets, named organizations, or citations. State that records "
    "are simulated and identify what must be validated locally."
)

task = st.text_area(
    "Planning question",
    value=default_task,
    height=250,
    help="You can refine the question. Evidence, engineering, and operational safeguards remain in force.",
)

with st.expander("Data and methodology supplied to the AI"):
    st.text(context)

if st.button("Generate structured resilience plan", type="primary"):
    if not task.strip():
        st.warning("Enter a planning question before generating an analysis.")
    else:
        with st.spinner("Generating a structured advisory plan with Groq..."):
            try:
                response = ask_floodresilience_ai(task, context=context)
                st.markdown("### AI-generated resilience advisory")
                st.markdown(response)
                st.caption(
                    "AI-generated advisory output. All community records are simulated. "
                    "No live hazard or warning feeds are connected. No citations or "
                    "local evidence have been independently verified."
                )
            except Exception as exc:
                st.error(f"AI service unavailable: {exc}")

st.warning(
    "This advisor is not an official forecasting, monitoring, warning, evacuation, "
    "rescue, or emergency-dispatch system. Validate all proposals with relevant "
    "authorities, technical professionals, and community stakeholders."
)
page_footer("AI output is advisory and requires human review.")
