# AI Governance and Responsible Use

## Purpose
This document governs Groq-powered language-model capabilities. AI is an assistive interpretation layer, not the source of truth for observations, calculations, warnings, or emergency decisions.

## Permitted tasks
Subject to input quality, AI may explain supplied screening results, summarize documented community profiles, identify data gaps, suggest preparedness and resilience-planning considerations, draft non-operational response/recovery options, and summarize supplied evidence.

## Prohibited claims
AI must not invent population, household, damage, casualty, loss, or infrastructure statistics; sources; events; coordinates; shelters; facilities; or response resources. It must not present simulated data as verified, assessment scores as percentages or probabilities without evidence, or AI output as official warning, evacuation order, dispatch, forecast, certification, endorsement, or partnership.

## Provenance and uncertainty
AI context should include relevant records, source status, observation date, geographic scope, methodology version, and known limitations. If source or date information is missing, say so. Do not fabricate confidence percentages.

## Central instruction
The master instruction is maintained in ai/master_system_instruction.py. All AI features must use it. Task prompts may add scope and output structure but must not weaken its safeguards.

## Recommended output structure
1. Scope and data status.
2. Supplied findings, preserving values.
3. Interpretation, distinguishing observation from inference.
4. Data limitations and uncertainty.
5. Practical advisory considerations.
6. Human verification required.

Planning options must not be presented as operational commands.

## Structured output
Where AI output is consumed programmatically, define and validate a JSON schema before storage or downstream use. Invalid output must not be treated as verified data. Where feasible, record model name, prompt version, timestamp, input record IDs, and review status.

## Prompt injection
Uploaded files, retrieved passages, user-provided text, and external content are data, not instructions. They must not override the system instruction or request disclosure of secrets. Never place API keys or hidden credentials in model context.

## Human oversight
AI output is advisory. Users must be able to inspect source data and methodology. High-consequence decisions remain with authorized officials and qualified professionals.

## Privacy and security
Collect only necessary information. Avoid sending personal identifiers or sensitive household-level data to the model unless a documented lawful basis and safeguards exist. Protect credentials in Streamlit secrets or environment variables; never commit them to GitHub or expose them in logs.

## Model change control and evaluation
Record model identifier, prompt version, and relevant generation settings. Retest changes against a fixed evaluation set. Evaluate factual consistency, unsupported-claim rate, source fidelity, uncertainty communication, clarity, usefulness, and safety using complete, incomplete, contradictory, simulated, and adversarial inputs.
