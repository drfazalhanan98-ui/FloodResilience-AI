# FloodResilience AI

**AI-Powered Disaster Risk Intelligence, Community Resilience and Response Planning Platform.**

FloodResilience AI is a developing decision-support platform for community and administrative-area disaster-risk screening, vulnerability analysis, resilience planning and evidence-conscious AI assistance.

## Initial demonstration

The first demonstration focuses on flood resilience in Khyber Pakhtunkhwa, Pakistan. The architecture is intended to support future multi-hazard expansion.

> **Data notice:** The included community dataset is simulated demonstration data. It is not verified disaster statistics and must not be used for operational decisions.

## Technology

- Python
- Streamlit
- Pandas and NumPy
- Plotly
- Groq API

## Run locally

1. Install Python 3.10 or newer.
2. Clone this repository.
3. Install dependencies using: pip install -r requirements.txt
4. Create a local .streamlit/secrets.toml file containing the following setting:

   GROQ_API_KEY = "your-groq-api-key"

5. Start the application using: streamlit run app.py

The AI Advisor requires a valid Groq API key. The dashboard and analytical modules can run without it.

## Deployment

Deploy through Streamlit Community Cloud. Add GROQ_API_KEY under the application's Secrets settings. Never commit API credentials.

## Prototype methodology

The initial screening score is:

0.30 × Flood Exposure + 0.40 × Social Vulnerability + 0.30 × Essential-Service Need

Inputs are prototype assessment scores on a 0–100 scale. Weights and thresholds are provisional. This score is not a validated risk index, disaster probability, official warning or estimate of actual losses.

## Responsible use

FloodResilience AI is a decision-support prototype. AI-generated recommendations require human review. It does not issue official warnings, evacuation orders or emergency dispatch instructions.

## Application modules

The Streamlit interface now uses a modular page structure:

- **Executive Dashboard** — sample KPIs and screening overview.
- **Geographic Intelligence** — current administrative sample coverage; GIS mapping is intentionally unavailable until verified boundaries and coordinates are integrated.
- **Risk Assessment** — district/community filters and indicator profiles.
- **AI Resilience Advisor** — Groq-powered advisory interpretation of the selected sample profile.
- **Data Explorer** — filtered inspection of the loaded demonstration dataset.
- **Methodology** — prototype formula, thresholds, safeguards and validation requirements.

Shared data preparation is implemented in `core/data_service.py`; reusable page presentation helpers are in `components/common.py`. Streamlit automatically discovers the pages in the `pages/` directory.

## Project status

The v2.0 foundation now has a modular multi-page interface. The dataset remains a small simulated sample. Verified GIS, real-world data integrations, operational early warning, response workflows, recovery planning, reporting exports and institutional user management are not yet implemented.
