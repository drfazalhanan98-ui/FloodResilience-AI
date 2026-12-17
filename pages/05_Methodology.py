import streamlit as st
from components.common import page_footer, page_header
from config import APP_VERSION, APP_BUILD_ID, DEFAULT_GROQ_MODEL, get_runtime_git_sha

st.set_page_config(page_title="Methodology | FloodResilience AI", page_icon="📐", layout="wide")
page_header("Methodology", "Transparent assumptions, limitations and validation requirements")

with st.expander("System information — verify which build is running", expanded=True):
    commit = get_runtime_git_sha()
    st.write({
        "Application version": APP_VERSION,
        "Build ID": APP_BUILD_ID,
        "Git commit": commit or "Not exposed by hosting environment",
        "Configured AI model": DEFAULT_GROQ_MODEL,
        "Deployment branch": "main (expected Streamlit deployment configuration)",
    })
    st.caption("The version and build ID identify the source release. The Git commit is shown only when the hosting environment provides it; this page does not infer a deployed commit or deployment time.")

st.subheader("Prototype Flood Screening Score")
st.latex(r"0.30\\times FE + 0.40\\times SV + 0.30\\times ESN")
st.markdown("- **FE:** Flood exposure assessment score (0–100)\\n- **SV:** Social vulnerability assessment score (0–100)\\n- **ESN:** Essential-service need assessment score (0–100)")
st.subheader("Provisional classification thresholds")
st.table({"Classification": ["Low", "Moderate", "High", "Very High"], "Score range": ["0–24.99", "25–49.99", "50–74.99", "75–100"]})
st.warning("Weights and thresholds are provisional design assumptions. The score is not a validated risk index, probability of flooding, official DRR classification or forecast.")
st.subheader("Interpretation safeguards")
st.markdown("- Inputs are assessment scores, not automatically percentages or probabilities.\\n- Missing observations must not be silently converted to zero.\\n- Do not multiply assessment scores by household counts to estimate affected households.\\n- AI must not recalculate or override the risk engine.\\n- Confidence and data quality must be reported separately from risk score.\\n- Aggregation requires an explicit denominator and defensible weighting method.")
st.subheader("Validation required before operational use")
st.write("Expert content review; construct and criterion validation; field validation; sensitivity analysis; inter-rater reliability; temporal and spatial validation; and equity review.")
page_footer("See docs/RISK_METHODOLOGY.md and docs/AI_GOVERNANCE.md for the full technical basis.")
