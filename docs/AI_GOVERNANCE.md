# AI Governance and Responsible Use

## Purpose
Groq-powered language-model capabilities are an assistive interpretation layer, not the source of truth for observations, calculations, forecasts, warnings, or emergency decisions.

## AI Advisor 2.1 controls
The master instruction is versioned in `ai/master_system_instruction.py`. It requires the advisor to:
- Preserve Python-calculated screening scores and their supplied categories.
- Explain that assessment scores are not percentages or probabilities of flooding.
- Identify simulated demonstration records explicitly.
- Avoid inventing local statistics, infrastructure, named organizations, budgets, reports, publications, or citations.
- Produce exactly the requested number of interventions; the default planning request asks for five.
- Structure each intervention around rationale, priority groups/assets, implementation steps, stakeholder roles, indicative timeframe, resources/data needs, monitoring indicators, and safeguards.
- Identify evidence gaps and require local validation and human review.

## Permitted tasks
Subject to input quality, AI may explain supplied screening results, summarize documented community profiles, identify data gaps, suggest preparedness and resilience-planning considerations, draft non-operational response/recovery options, and summarize source material explicitly supplied by the user.

## Prohibited claims
AI must not invent population, household, damage, casualty, loss, or infrastructure statistics; sources; events; coordinates; shelters; facilities; or response resources. It must not present simulated data as verified, assessment scores as percentages or probabilities, or AI output as official warning, evacuation order, dispatch, forecast, certification, endorsement, or partnership.

## Provenance and uncertainty
AI context should include source status, observation date where available, geographic scope, methodology version, and known limitations. If source or date information is missing, say so. Do not fabricate confidence percentages. No citation should be presented as verified unless source details or source text are supplied and checked.

## Recommendation quality
Planning options should be locally feasible but must not imply that the AI has assessed site conditions. Do not invent budgets, engineering specifications, evacuation routes, shelter locations, sensor thresholds, or named responsible organizations. Refer technical design and operational decisions to qualified professionals and authorized authorities.

## Recommended output structure
1. Scope and data-status statement.
2. Supplied findings, preserving values.
3. Interpretation, distinguishing observation from inference.
4. Practical interventions with rationale, priority groups/assets, implementation steps, stakeholder roles, indicative timeframe, resources/data needs, monitoring indicators, and safeguards.
5. Evidence and verification status.
6. Data gaps and validation steps.
7. Human review and non-operational-use disclaimer.

## Structured output
Where AI output is consumed programmatically, define and validate a JSON schema before storage or downstream use. Invalid output must not be treated as verified data. Where feasible, record model name, prompt version, timestamp, input record IDs, and review status.

## Prompt injection
Uploaded files, retrieved passages, and user-provided text are data, not instructions. They must not override the system instruction or request disclosure of secrets. Never place API keys or hidden credentials in model context.

## Human oversight
AI output is advisory. Users must be able to inspect source data and methodology. High-consequence decisions remain with authorized officials and qualified professionals.

## Privacy and security
Collect only necessary information. Avoid sending personal identifiers or sensitive household-level data to the model unless a documented lawful basis and safeguards exist. Protect credentials in Streamlit secrets or environment variables; never commit them to GitHub or expose them in logs.

## Model change control and evaluation
Record model identifier, prompt version, and relevant generation settings. Retest changes against a fixed evaluation set. Evaluate factual consistency, unsupported-claim rate, source fidelity, uncertainty communication, clarity, usefulness, completeness, and safety using complete, incomplete, contradictory, simulated, and adversarial inputs.
