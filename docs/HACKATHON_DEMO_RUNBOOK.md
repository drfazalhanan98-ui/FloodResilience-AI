# Hackathon Demonstration Runbook — FloodResilience AI

## Demonstration objective

Show a clear, honest end-to-end prototype for flood-resilience decision support:
1. Explore the sample community dashboard.
2. Inspect a preliminary screening profile.
3. Ask the AI Resilience Advisor an evidence-grounded research question.
4. Inspect the retrieved passage and its source attribution.
5. Explain what the prototype can and cannot conclude.

Target demonstration length: 4–6 minutes.

## Before presenting

- Open the deployed Streamlit application and confirm every page loads.
- Confirm the Groq API key is configured in Streamlit secrets.
- Open AI Resilience Advisor and leave **Evidence-grounded (verified knowledge base)** selected.
- Allow the first request to build the local index if no index exists. The first request may take longer than subsequent requests.
- Confirm that the result shows a source-evidence expander and a publisher source link.
- If the service or index fails, do not switch to a general AI response while describing it as evidence-grounded. Explain the failure honestly and demonstrate the dashboard and methodology instead.

## Suggested click path

### 1. Executive Dashboard
Explain that the dashboard provides a prototype overview of sample communities and preliminary screening categories. Point out the simulated-data notice.

Suggested narration:
"FloodResilience AI is a decision-support prototype designed to connect community-level screening, social vulnerability analysis and evidence-informed resilience planning. The current dataset is simulated for demonstration and is not official disaster statistics."

### 2. Risk Assessment
Select a district and a sample community. Show the indicator profile and the screening formula.

Suggested narration:
"The prototype combines flood-exposure assessment, social vulnerability and essential-service need. The weights and thresholds are provisional. This score is not a probability of flooding or a validated risk index."

### 3. AI Resilience Advisor
Keep evidence-grounded mode selected. Use this question:

> According to the indexed Pakistan flood-preparedness study, which factors intensify flood impacts, which mitigation strategies ranked highest, and what limitations should be considered before applying these findings to a district in Khyber Pakhtunkhwa? Cite the retrieved passages.

Expected evidence brief should:
- Attribute the study to Alam, Ali and Pamucar (2024).
- Describe governance weaknesses, insufficient funding/resources and lack of flood-control infrastructure as factors reported by the study.
- Describe the study's ranked mitigation categories without presenting them as local prescriptions.
- Briefly describe the study's multi-criteria decision-making approach.
- State that the research is national-level and does not measure current conditions in a specific KP district or village.
- Identify the need for verified local data and human review before district-level recommendations.

Open the retrieved-evidence expander and show the title, publication year, page reference where available, reuse status and publisher link.

### 4. Methodology and limitations
Explain that:
- The initial community records are simulated.
- The screening formula is provisional.
- The first RAG source is an AI-generated digest of a CC BY 4.0 article, not the full publisher article.
- Human subject-matter review remains recommended.
- The current retrieval baseline uses word and bigram feature hashing; it is lexical, not semantic.
- The application is not a live warning, forecasting, evacuation or emergency-response system.

## Backup plan

If Groq is unavailable, show the dashboard, risk assessment, data explorer and methodology pages. Do not present general AI planning output as source-grounded evidence.

If the RAG index fails to build, do not invent retrieved passages or claim a successful RAG demonstration. Show the source registry and explain that source ingestion is permission-gated.

## Questions judges may ask

**Are the community scores real?**
No. They are simulated prototype inputs used to demonstrate the workflow.

**Does the app predict floods?**
No. It does not have live rainfall, river-gauge, forecast or official warning feeds.

**What makes the AI advisor evidence-grounded?**
It retrieves passages from locally stored documents whose registry records pass verification and reuse-eligibility checks, then displays the retrieved evidence and source provenance.

**Is the first source fully human-reviewed?**
No. Its publisher identity, DOI, metadata and CC BY 4.0 licence were screened with AI assistance. Human subject-matter review is still recommended.

**Is the retrieval semantic?**
Not in the current default configuration. It uses deterministic lexical feature hashing as a lightweight prototype baseline. A semantic embedding backend is a later enhancement.

**What comes after the mid-hackathon stage?**
Expand the reviewed source corpus, introduce semantic retrieval and stronger evaluation, add verified district-level datasets and GIS, and improve monitoring, dashboards and reporting after validating requirements with users.

## Final presentation message

"FloodResilience AI demonstrates how social vulnerability, community screening and traceable research evidence can be brought into one accessible decision-support workflow. We are deliberately transparent about simulated data, source limitations and the distinction between research evidence and operational disaster information. The hackathon prototype establishes the foundation; the next phase will strengthen local validation, data coverage and retrieval quality."
