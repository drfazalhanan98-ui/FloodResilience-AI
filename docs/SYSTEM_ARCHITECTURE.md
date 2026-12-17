# System Architecture

## Architecture principles
The initial release uses a modular monolithic Python application built with Streamlit. This keeps deployment manageable for a small prototype while separating data, analytical, AI, presentation, and configuration responsibilities. It is not a microservices architecture.

## Logical layers
1. Presentation: Streamlit pages, navigation, forms, dashboards, tables, maps, and charts.
2. Application logic: workflows, filters, access checks when introduced, and coordination between modules.
3. Analytics: deterministic calculations, risk screening, aggregation, and reporting.
4. Geographic intelligence: administrative identifiers, boundary files, spatial joins, and map rendering.
5. AI assistance: centralized Groq client, master instruction, task prompts, and output validation.
6. Data management: loading, validation, provenance, storage, and export.

## Data flow
1. A user selects a module and geographic/time filters.
2. The application loads the relevant records.
3. Data validation checks structure, values, missingness, and source status.
4. Deterministic analytical functions calculate reproducible results.
5. The presentation layer displays results with methodology and data-quality disclosures.
6. If requested, the AI layer receives only relevant contextual records and limitations.
7. AI output is displayed as advisory material and is not allowed to overwrite source records or deterministic scores.

## Current technology
- Python application runtime.
- Streamlit user interface.
- Pandas and NumPy for data processing.
- Plotly for interactive charts.
- Groq API for language-model assistance.
- GitHub for source control and automated tests.
- Streamlit Community Cloud as the initial deployment target.

## Initial repository structure
- app.py: Streamlit entry point.
- config.py: application constants and secret access.
- core/: data validation and deterministic analytical functions.
- ai/: centralized Groq integration and AI governance instruction.
- data/: clearly labelled demonstration datasets.
- docs/: product, methodology, architecture, governance, and testing documentation.
- tests/: automated unit tests.
- .github/workflows/: CI test automation.

## Data storage evolution
The first prototype uses CSV and GeoJSON files for portability. A later release may use PostgreSQL/PostGIS for multi-user workflows, relational integrity, spatial querying, and auditability. Migration should preserve stable identifiers, source metadata, and methodology versions.

## Geographic layer
The geographic module must use authoritative or otherwise documented administrative boundaries. Every boundary dataset must record publisher, source URL or citation, version/date, coordinate reference system, and license/usage terms. No community coordinates or boundaries may be invented. Missing spatial coverage must be visibly distinguished from low risk.

## AI layer
All model requests pass through the centralized Groq client and master system instruction. API credentials remain in Streamlit secrets or environment variables. AI receives a limited context and may explain, summarize, and suggest. It may not alter authoritative observations or risk-engine outputs.

## Security and reliability
- Keep credentials outside source control.
- Validate uploaded or externally supplied data before processing.
- Handle unavailable AI services without disabling non-AI functions.
- Keep deterministic calculations separate from language-model generation.
- Record model and methodology versions for reproducibility.
- Test critical analytical functions before deployment.

## Future scaling
As requirements mature, introduce authentication and role-based access, managed relational storage, background processing, formal audit logs, geospatial services, and API integrations only when there is a clear operational need and a governance model.
