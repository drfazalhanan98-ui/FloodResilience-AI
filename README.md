# FloodResilience AI

**AI-powered disaster-risk intelligence, community resilience and evidence-grounded planning prototype.**

FloodResilience AI is a developing decision-support platform for community and administrative-area flood-risk screening, vulnerability analysis, resilience planning and evidence-conscious AI assistance.

## Hackathon demonstration scope

The initial demonstration focuses on flood resilience in Khyber Pakhtunkhwa, Pakistan. The current prototype combines:
- An executive dashboard using clearly labelled simulated demonstration records.
- Community screening and indicator-profile exploration.
- An AI Resilience Advisor with evidence-grounded and general-planning modes.
- A curated, permission-aware RAG knowledge base with source passages and provenance.
- A documented prototype methodology and responsible-use boundaries.

> **Data notice:** The included community dataset is simulated demonstration data. It is not verified disaster statistics and must not be used for operational decisions.

## Technology

- Python and Streamlit
- Pandas, NumPy and Plotly
- Groq API for AI generation
- Local RAG pipeline with persistent index and source provenance
- Lightweight deterministic word-and-bigram feature hashing as the default retrieval baseline

## Run locally

1. Install Python 3.10 or newer.
2. Clone this repository.
3. Install dependencies: `pip install -r requirements.txt`
4. Create `.streamlit/secrets.toml` with:

   ```toml
   GROQ_API_KEY = "your-groq-api-key"
   ```

5. Start the application: `streamlit run app.py`

The dashboard and analytical modules can run without a Groq key. AI generation requires a valid `GROQ_API_KEY`.

## RAG and evidence-grounded mode

The AI Resilience Advisor defaults to **Evidence-grounded (verified knowledge base)**. If the vector index is absent, it attempts to build it on first use from local files whose registry entries pass the existing eligibility gate. It does not download source documents or infer reuse permission.

The initial RAG seed is an attributed, AI-generated research digest derived from this open-access article:

Alam, Z., Ali, Y., & Pamucar, D. (2024). Elevating Pakistan’s flood preparedness: A fuzzy multi-criteria decision making approach. *Financial Innovation, 10*, Article 140. https://doi.org/10.1186/s40854-024-00659-7

The digest is not the publisher's full article. Its source and CC BY 4.0 licence were screened with AI assistance; human subject-matter review is still recommended. The article reports national-level research findings and does not establish current conditions in any KP district or village.

**Retrieval limitation:** The default feature-hashing backend is lexical retrieval, not a semantic embedding model. It is a lightweight deployment baseline for this prototype. A semantic backend using Sentence Transformers is available as an optional later configuration.

The registry is fail-closed: a source must have verification, permitted reuse status, reviewer identity, review date and permission evidence. The NDMA post-monsoon report remains excluded because its reuse permission has not been established.

### Optional semantic retrieval

Install `requirements-rag.txt`, set `RAG_EMBEDDING_BACKEND=sentence-transformers`, and build the index with the same backend and model identity. Rebuild the index whenever the embedding backend/model/revision changes.

### Manual index build

```bash
pip install -r requirements.txt
python scripts/build_rag_index.py
```

The script writes `knowledge_base/vector_index.npz` and indexes only locally stored, registry-eligible sources.

## Prototype methodology

The initial screening score is:

`0.30 × Flood Exposure + 0.40 × Social Vulnerability + 0.30 × Essential-Service Need`

Inputs are prototype assessment scores on a 0–100 scale. Weights and thresholds are provisional. This score is not a validated risk index, disaster probability, official warning or estimate of actual losses.

## Application modules

- **Executive Dashboard** — sample KPIs and screening overview.
- **Geographic Intelligence** — administrative sample coverage; GIS mapping is unavailable until verified boundaries and coordinates are integrated.
- **Risk Assessment** — district/community filters and indicator profiles.
- **AI Resilience Advisor** — source-grounded research brief or clearly labelled general AI planning guidance.
- **Data Explorer** — filtered inspection of demonstration data.
- **Methodology** — prototype formula, thresholds, safeguards and validation requirements.

Shared data preparation is implemented in `core/data_service.py`; reusable page helpers are in `components/common.py`. Streamlit automatically discovers pages in `pages/`.

## Validation

The main-branch GitHub Actions test suite passed **233 tests** on 18 December 2026. This confirms automated code and integration tests; it does not substitute for a live deployment smoke test, human source review, field validation or operational certification.

## Responsible use and limitations

FloodResilience AI is a decision-support prototype. AI-generated recommendations require human review. It does not issue official warnings, evacuation orders, rescue instructions or emergency dispatch. It has no live rainfall, river-gauge, forecast, sensor or official alert feeds.

The included community data are simulated. The screening formula is provisional. The initial research digest requires human subject-matter review. The RAG retrieval baseline is lexical rather than semantic. Verified GIS, real-world data integrations, operational early warning, response workflows, recovery planning, reporting exports and institutional user management remain future development work.
