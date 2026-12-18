import os
from pathlib import Path

import streamlit as st

from ai.groq_client import VALIDATOR_BUILD_ID, ask_floodresilience_ai
from components.common import page_footer, page_header, simulated_data_notice
from config import BASE_DIR, DEFAULT_GROQ_MODEL
from core.data_service import load_dashboard_data
from rag.app_integration import load_advisor_pipeline
from rag.generation import generate_grounded_answer


def get_app_setting(name: str, default: str = "") -> str:
    """Read a deployment setting safely from Streamlit secrets or environment."""
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return value or os.getenv(name, default)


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
st.caption(f"Runtime safety validator: `{VALIDATOR_BUILD_ID}`")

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
    "established through a documented field assessment'), target-setting approach, "
    "measurement method, and monitoring frequency. Do not invent or assume numeric "
    "baselines, targets, percentages, rates, ratios, budgets, costs, capacity figures, "
    "warning thresholds, river levels, rainfall thresholds, evacuation triggers, or "
    "response-time commitments. Where no authoritative target exists, describe how "
    "it should be set after baseline measurement and consultation with competent "
    "authorities, technical professionals, and affected communities. Any indicative "
    "timeframe must be labelled as a planning estimate, not a standard or promise. "
    "Include key safeguards and dependencies. Do not describe scores as probabilities "
    "or likelihoods of flooding. Do not present proposed community communication as "
    "an existing or live early-warning service. Do not recommend DIY barriers, berms, "
    "embankments, channel works, or other structural measures; if a structural option "
    "is discussed, make qualified engineering assessment, authority approval, and "
    "downstream-impact assessment mandatory. Do not invent local facts, budgets, "
    "named organizations, or citations. State that records are simulated and identify "
    "what must be validated locally. Before responding, check every numerical claim "
    "and remove any value not supplied in the context or supported by a verified source."
)

task = st.text_area(
    "Planning question",
    value=default_task,
    height=250,
    help="Refine the question while retaining evidence, quantitative, engineering, and operational safeguards.",
)

mode = st.radio(
    "Choose the advisor mode",
    [
        "Evidence-grounded (verified knowledge base)",
        "General AI planning (not source-grounded)",
    ],
    index=1,
    help=(
        "Evidence-grounded mode answers only from passages retrieved from the "
        "curated knowledge base. General AI planning uses Groq without retrieved "
        "source evidence and must not be treated as a sourced research answer."
    ),
)

with st.expander("Data and methodology supplied to the AI"):
    st.text(context)

with st.expander("Knowledge-base status"):
    configured_index = get_app_setting("RAG_INDEX_PATH")
    index_path = Path(
        configured_index or (BASE_DIR / "knowledge_base" / "vector_index.npz")
    )
    st.write(f"Configured vector index: `{index_path}`")
    if index_path.is_file():
        st.success("A vector-index file is present. Its embedding identity and contents will be validated when loaded.")
    else:
        st.info(
            "No prebuilt vector index is present. With the lightweight hashing "
            "backend, the app will build an index on first use from locally stored "
            "registry-eligible sources only; it will not download unapproved documents."
        )
    st.caption(
        "A document is eligible only after verification, permitted reuse status, "
        "reviewer identity, review date, and permission evidence are recorded. "
        "The default hashing backend is a lightweight lexical retrieval baseline, "
        "not a semantic embedding model."
    )


@st.cache_resource(show_spinner=False)
def get_cached_pipeline(path: str, backend: str, model_name: str, model_revision: str):
    return load_advisor_pipeline(
        path,
        backend=backend,
        model_name=model_name,
        model_revision=model_revision,
        build_if_missing=True,
    )


if st.button("Generate resilience advisory", type="primary"):
    if not task.strip():
        st.warning("Enter a planning question before generating an analysis.")
    elif mode == "Evidence-grounded (verified knowledge base)":
        configured_backend = get_app_setting("RAG_EMBEDDING_BACKEND", "hashing")
        configured_model = get_app_setting(
            "RAG_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
        )
        configured_revision = get_app_setting("RAG_EMBEDDING_REVISION", "unspecified")
        try:
            with st.spinner("Loading and validating the curated knowledge base..."):
                pipeline = get_cached_pipeline(
                    str(index_path), configured_backend, configured_model, configured_revision
                )
            if pipeline.indexed_chunk_count == 0:
                st.warning(
                    "The configured index contains no retrievable passages. "
                    "No AI answer was generated. Add eligible, reviewed source "
                    "documents and rebuild the index before asking for an evidence-grounded answer."
                )
            else:
                with st.spinner("Retrieving source evidence and generating a grounded answer with Groq..."):
                    grounded_question = (
                        f"Planning question:\n{task}\n\n"
                        "Selected community profile context (simulated demonstration data; "
                        "not source evidence):\n"
                        f"{context}"
                    )
                    result = generate_grounded_answer(
                        pipeline,
                        grounded_question,
                        model=DEFAULT_GROQ_MODEL,
                    )
                if not result.evidence_records:
                    st.warning(
                        "No suitable evidence was retrieved for this question. "
                        "The system has abstained rather than generating an unsupported answer."
                    )
                else:
                    st.markdown("### Evidence-grounded resilience advisory")
                    st.markdown(result.answer)
                    st.markdown("#### Retrieved source evidence")
                    for number, evidence in enumerate(result.evidence_records, start=1):
                        source = evidence.get("source", {})
                        title = source.get("title") or "Source title not recorded"
                        issuer = source.get("issuing_organization") or "Issuing organization not recorded"
                        page_number = source.get("page_number")
                        label = f"[E{number}] {title}"
                        with st.expander(label):
                            st.write(f"**Issuing organization:** {issuer}")
                            if source.get("publication_year") is not None:
                                st.write(f"**Publication year:** {source['publication_year']}")
                            if page_number is not None:
                                st.write(f"**Page:** {page_number}")
                            if source.get("document_type"):
                                st.write(f"**Document type:** {source['document_type']}")
                            if source.get("geographic_relevance"):
                                st.write(f"**Geographic relevance:** {source['geographic_relevance']}")
                            if source.get("verification_status"):
                                st.write(f"**Verification status:** {source['verification_status']}")
                            if source.get("license_status"):
                                st.write(f"**Reuse status:** {source['license_status']}")
                            if source.get("source_url"):
                                st.markdown(f"[Open source document]({source['source_url']})")
                            st.markdown("**Retrieved passage**")
                            st.write(evidence["text"])
                    st.caption(
                        "Evidence labels refer only to the passages displayed above. "
                        "Retrieval similarity is a ranking signal, not a probability or proof of correctness."
                    )
        except FileNotFoundError:
            st.error(
                "Evidence-grounded mode is unavailable because no vector index was found. "
                "The application has not substituted general AI knowledge for missing sources."
            )
        except Exception as exc:
            st.error(f"Unable to load or use the evidence knowledge base: {exc}")
    else:
        with st.spinner("Generating clearly labelled general planning guidance with Groq..."):
            try:
                response = ask_floodresilience_ai(task, context=context)
                st.markdown("### General AI planning guidance — not source-grounded")
                st.markdown(response)
                st.warning(
                    "This response was generated without retrieved source documents. "
                    "It is not a literature-based or evidence-cited answer. Verify "
                    "all factual claims, local conditions, and recommendations independently."
                )
            except Exception as exc:
                st.error(f"AI service unavailable: {exc}")

st.warning(
    "This advisor is not an official forecasting, monitoring, warning, evacuation, "
    "rescue, or emergency-dispatch system. Validate all proposals with relevant "
    "authorities, technical professionals, and community stakeholders."
)
page_footer("AI output is advisory and requires human review.")
