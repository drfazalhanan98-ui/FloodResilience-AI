# Project Status — FloodResilience AI v2.0

## Current milestone: RAG Foundation 1.0 (AI Advisor 2.2 baseline)

**Completed**
- Central configuration, validated sample-data loader and deterministic prototype risk engine.
- Groq API client with blank-prompt validation and response capacity for structured advisory plans.
- Versioned AI instruction with safeguards against probability misinterpretation, fabricated citations, invented local facts, and unsupported operational claims.
- AI Resilience Advisor page with selected-community screening metrics, methodology context, simulated-data notice, and structured five-intervention planning prompt.
- Advisor 2.2 safeguards for structural interventions, downstream impacts, proposed versus operational early warning, and indicator baselines/targets/method/frequency.
- Executive dashboard refactored to use shared cached data preparation.
- Shared presentation helpers and data service.
- Streamlit pages for Geographic Intelligence, Risk Assessment, AI Resilience Advisor, Data Explorer and Methodology.
- Geographic page withholds maps until authoritative boundaries and verified coordinates are integrated.
- Technical documentation and automated tests for rendering, filtering, AI integration behavior, and governance safeguards.
- RAG Foundation 1.0: local TXT/Markdown ingestion, optional page-aware PDF ingestion, provenance-preserving chunking, a lazy Sentence Transformers adapter, NumPy cosine-similarity retrieval, and offline retrieval tests.
- RAG architecture and knowledge-base governance policies documenting source verification, copyright, evidence traceability, and retrieval limitations.
- GitHub Actions run #46 passed: 52 tests.

## Current limitations
- Current dataset contains six simulated community records from three districts only.
- No authoritative GIS boundary/coordinate dataset is integrated.
- No live hazard feeds, forecasting, official warnings, emergency dispatch or operational response workflows.
- No validated field risk index; prototype weights and thresholds remain provisional.
- AI-generated interventions are advisory; no external source-verification or retrieval layer is connected.
- No production database, authentication, role-based access or audit trail.
- RAG retrieval is not yet integrated with the live AI Advisor; the current vector index is in-memory and is not persisted.
- No curated, independently reviewed source collection has yet been loaded into the knowledge base. Ingested documents default to unverified.

## Next engineering priorities
1. Build a curated, metadata-validated disaster-resilience knowledge collection from permitted and reviewable sources.
2. Add persistent index build/load with reproducible embedding-model and index-version metadata.
3. Integrate retrieved passages and source references into the Groq AI Advisor with evidence-grounding and abstention controls.
4. Add an evidence display in Streamlit and evaluate retrieval relevance, citation traceability, and unsupported claims.
5. Test the updated AI output in the deployed application, especially engineering safeguards and indicator measurability.
6. Add authoritative geographic boundary and real-data ingestion only after selecting documented sources.

## Release discipline
Do not describe planned capabilities as operational. All simulated values must remain labelled. AI output is advisory and subject to human review. No citation should be represented as verified unless its source details or text have been supplied and checked.
