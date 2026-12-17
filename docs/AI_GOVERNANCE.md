# AI Governance and Responsible Use

## Purpose
Groq-powered language-model capabilities are an assistive interpretation layer, not the source of truth for observations, calculations, forecasts, warnings, or emergency decisions.

## AI Advisor 2.3 controls
The master instruction is versioned in `ai/master_system_instruction.py`. It requires the advisor to:
- Preserve Python-calculated screening scores and supplied categories; never describe them as likelihoods or probabilities.
- Identify simulated demonstration records and state that no live hazard or warning feeds are connected unless an integration is explicitly documented.
- Avoid inventing local statistics, infrastructure, named organizations, budgets, reports, publications, or citations.
- Require numerical factual claims—including baselines, targets, percentages, rates, counts, distances, elevations, river levels, warning thresholds, shelter-capacity ratios, budgets, and response-time commitments—to be traceable to supplied data or an explicitly provided verified source.
- State that unavailable baselines must be established through documented field assessment; never substitute assumed values.
- Describe target-setting processes when no authoritative numeric target exists, rather than inventing targets, thresholds, ratios, or performance commitments.
- Prohibit invented numeric river, rainfall, flow, or sensor thresholds for warning or evacuation.
- Permit indicative implementation timeframes only when clearly labelled as planning estimates requiring local feasibility review.
- Require a final numerical-claim audit before the response is returned.
- Produce exactly the requested number of interventions; the default planning request asks for five.
- Structure interventions around rationale, priority groups/assets, implementation steps, stakeholder roles, indicative timeframe, resources/data needs, measurable indicators, and safeguards.
- For each indicator, specify its baseline (or that it must be established), target-setting approach, measurement method, and monitoring frequency.
- Treat proposed community communication arrangements as proposals, not operational early-warning services.
- Prohibit do-it-yourself structural works. Any structural option requires site-specific hydrological/geotechnical assessment, qualified engineering design, relevant-authority approval, and downstream/neighbouring-impact assessment.

## Permitted tasks
Subject to input quality, AI may explain supplied screening results, summarize documented community profiles, identify data gaps, suggest preparedness and resilience-planning considerations, draft non-operational planning options, and summarize source material explicitly supplied by the user.

## Prohibited claims
AI must not invent population, household, damage, casualty, loss, or infrastructure statistics; sources; events; coordinates; shelters; facilities; or response resources. It must not present simulated data as verified, assessment scores as percentages or probabilities, or AI output as official warning, evacuation order, dispatch, forecast, certification, endorsement, or partnership. It must not invent numeric baselines, targets, thresholds, ratios, costs, capacities, or response commitments.

## Provenance and uncertainty
AI context should include source status, observation date where available, geographic scope, methodology version, and known limitations. If source or date information is missing, say so. Do not fabricate confidence percentages. No citation should be presented as verified unless source details or source text are supplied and checked.

## Human oversight
AI output is advisory. Users must inspect source data and methodology. High-consequence decisions remain with authorized officials and qualified professionals.

## Privacy and security
Collect only necessary information. Avoid sending personal identifiers or sensitive household-level data to the model unless a documented lawful basis and safeguards exist. Protect credentials in Streamlit secrets or environment variables; never commit credentials or expose them in logs.

## Evaluation and change control
Retest prompt changes against a fixed evaluation set. Evaluate factual consistency, unsupported-claim rate, source fidelity, uncertainty communication, clarity, usefulness, completeness, engineering safety, and operational-claim safety using complete, incomplete, contradictory, simulated, and adversarial inputs.
