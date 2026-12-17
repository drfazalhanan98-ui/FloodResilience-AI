# Project Status — FloodResilience AI v2.0

## Current state

**RAG Foundation 1.18 — Streamlit Evidence Integration is merged into `main`.**

The repository now contains a governed retrieval-augmented generation foundation and a separate evidence-grounded mode in the Streamlit AI Resilience Advisor. The latest GitHub Actions Python test run for the merge commit completed successfully (run #92).

## Implemented capabilities

- Streamlit application with Executive Dashboard, Geographic Intelligence, Risk Assessment, AI Resilience Advisor, Data Explorer, and Methodology pages.
- Shared data loading and deterministic prototype screening calculation.
- Groq-powered general AI planning mode, explicitly labelled as not source-grounded.
- Governed document registry and fail-closed retrieval eligibility checks.
- Controlled TXT, Markdown, and supported PDF ingestion with provenance and SHA-256 checksums.
- Provenance-aware chunking and deterministic chunk identifiers.
- Evidence records with allowlisted source metadata.
- Grounded answer prompting with evidence labels, untrusted-evidence boundaries, and abstention instructions.
- Integrated retrieval pipeline, persistent vector-index save/load, and embedding-identity validation.
- Document deduplication and controlled version replacement.
- Retrieval evaluation metrics, versioned benchmarks, regression gates, and metadata-only observability.
- Streamlit Advisor integration that loads an existing index, displays retrieved passages and available source metadata, and abstains when evidence is unavailable.

## Current knowledge-base status

- The document registry currently contains a reviewed NDMA post-monsoon infrastructure assessment candidate.
- Its reuse status is unknown, it is not archived in the repository, and it remains ineligible for retrieval.
- No approved source corpus or production vector index is currently available.
- Therefore, evidence-grounded mode is implemented in the application but cannot yet provide source-grounded answers from an approved corpus.
- General AI planning remains available separately and must not be represented as evidence-grounded.

## Data, methodology, and operational limitations

- The demonstration dataset contains six simulated community records from three districts; it is not verified KP administrative or field data.
- The screening formula (30% flood exposure, 40% social vulnerability, 30% essential-service need) and category thresholds are provisional and not validated as an official risk index.
- No authoritative GIS boundary/coordinate dataset is integrated.
- No live rainfall, river-gauge, forecast, sensor, or official warning feeds are connected.
- No forecasting, operational early-warning, evacuation, dispatch, rescue, or emergency-response workflow is implemented.
- AI-generated planning content is advisory and requires human and technical review.
- No production database, authentication, role-based access control, or institutional audit trail is implemented.

## Next priorities — evidence-led, not milestone-count driven

1. Run a post-merge smoke test of the hosted Streamlit application and confirm the latest deployment is serving the merged code.
2. Curate a small, high-quality source corpus with documented provenance and permitted reuse.
3. Build a reproducible persistent index only from registry-eligible documents.
4. Evaluate retrieval relevance, citation traceability, abstention behavior, and unsupported claims using human-reviewed questions and relevance labels.
5. Validate the prototype risk methodology and replace simulated records only when authoritative, documented data are available.
6. Improve deployment reliability, usability, and demonstration materials based on observed testing.

## Release discipline

Do not describe planned capabilities as operational. Label simulated values and provisional methods. Do not represent a source as verified or eligible unless its identity, content, and permitted-use basis have been checked and recorded. Do not present AI output as official warnings or emergency instructions.
