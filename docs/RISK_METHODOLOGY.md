# Risk Assessment and Analytical Methodology

## Purpose and status
This document governs the analytical principles of FloodResilience AI. The first release is a transparent flood-screening prototype for demonstration and methodological development. It is not an official disaster-risk index, validated forecast, or operational early-warning system.

## Core concepts
- Hazard: a potentially damaging physical event or process, such as riverine flooding, flash flooding, landslides, or extreme heat.
- Exposure: people, housing, infrastructure, livelihoods, services, or assets located where a hazard may occur.
- Vulnerability: conditions that increase susceptibility to harm. These may be social, economic, physical, environmental, or institutional.
- Capacity/resilience: resources, capabilities, networks, preparedness, and systems that help anticipate, withstand, respond to, and recover from impacts.
- Risk: potential adverse consequences arising from the interaction of hazard, exposure, vulnerability, and capacity.

These concepts are not interchangeable. A vulnerability score alone is not measured disaster risk. A hazard score alone does not establish the number of people exposed.

## Distinguish analytical products
- Risk assessment is a structured analysis of hazard, exposure, vulnerability, capacity, impacts, and uncertainty.
- Risk screening is a preliminary method for prioritizing where further investigation may be useful.
- Risk classification applies defined categories to a score using explicit thresholds.
- Forecasting estimates a future hazard or impact using a specified model, data, forecast horizon, and validation evidence.
- Early warning is an end-to-end arrangement involving risk knowledge, monitoring/forecasting, communication, and response capability. A dashboard or AI-generated statement alone is not an early-warning system.

## Multi-hazard architecture
Use hazard-specific analytical modules. Do not apply one universal formula indiscriminately to floods, earthquakes, landslides, droughts, heatwaves, and storms. Each hazard module requires documented hazard measures, relevant exposure and vulnerability indicators, spatial and temporal reference units, capacity measures where appropriate, and explicit uncertainty and validation status.

## Initial flood demonstration model
The current prototype formula is:

Screening Score = 0.30 × Flood Exposure + 0.40 × Social Vulnerability + 0.30 × Essential-Service Need

Each input is a 0–100 assessment score in the demonstration dataset. A score of 80 is not automatically 80 percent and is not an 80 percent probability.

Included dimensions:
- Flood exposure assessment score: 30%.
- Social vulnerability assessment score: 40%.
- Essential-service need assessment score: 30%.

Housing damage and livelihood loss are excluded from the current formula. They must not be silently added. Future inclusion requires a conceptual rationale, indicator definitions, a weight-setting procedure, data review, and validation.

This is a prototype screening score, not a validated risk index, official DRR index, disaster probability, forecast, or verified estimate of affected households, damaged houses, or financial losses. Weights are provisional design assumptions.

## Provisional classification thresholds
| Category | Score |
|---|---:|
| Low | 0 to less than 25 |
| Moderate | 25 to less than 50 |
| High | 50 to less than 75 |
| Very High | 75 to 100 |

Thresholds are inherited from the prototype implementation and are not empirically calibrated. Review them through sensitivity analysis and, where suitable reference data exist, criterion validation.

## Missing data and coverage
- Never replace unknown, not-collected, not-reported, withheld, or unavailable observations with zero.
- Distinguish missingness reasons.
- Do not calculate a complete score when a required input is missing.
- Report the number and proportion of records with complete required indicators.
- Do not renormalize weights silently. Any partial-score method requires prior justification, clear disclosure, and testing.
- An unassessed community is not a low-risk community.

## Geographic aggregation
Do not simply average community scores to produce district, provincial, or national results without considering purpose and coverage. Possible methods include unweighted means, population-weighted means, household-weighted means, area-weighted summaries, and distributional summaries. Every aggregate must state its denominator, number of assessed units, coverage proportion, weighting method, and missing-data treatment. Keep simulated and verified records separate.

## Confidence and uncertainty
Report evidence confidence separately from the risk score. Consider source traceability, observation date, measurement method, geographic precision, completeness, representativeness, and verification status. Do not invent a confidence percentage. A high numerical score based on weak evidence must be described as such.

## Spatial analysis
Use documented administrative boundaries and identify their source, version, date, and coordinate reference system. Never invent community coordinates or boundaries. Overlay hazard footprints, population, buildings, roads, and services only when spatial reference, scale, date, and positional accuracy are suitable. Distinguish observations, derived estimates, and illustrative layers.

## Scenario and temporal analysis
Scenarios must state assumptions, input values, reference date, and purpose. A scenario is not a forecast. Temporal comparisons require compatible definitions, measurement methods, boundaries, and reference periods.

## Validation and calibration plan
1. Content validity: expert review of concepts and indicators.
2. Construct validity: test whether indicators represent intended constructs.
3. Criterion validity: compare with independent reference outcomes where available.
4. Field validation: review selected communities with local experts and stakeholders.
5. Sensitivity analysis: test alternative weights, thresholds, and assumptions.
6. Inter-rater reliability: assess consistency for human-rated indicators.
7. Temporal and spatial validation: test transferability without data leakage.
8. Equity review: examine whether data gaps or model choices disadvantage particular populations or areas.

## AI interpretation
The Python risk engine is authoritative for prototype arithmetic and classification. AI may explain supplied results, identify limitations, and suggest planning questions. It must not silently recalculate scores, invent missing values, claim validation, or infer actual losses from assessment scores.

## Governance and acceptance
Each methodology release must have a version, effective date, owner/reviewer, change log, formula, indicator definitions, thresholds, validation evidence, and known limitations. Scores must be reproducible; coverage and data status must be visible; simulated data must be labelled; and AI must not present screening results as forecasts or verified impacts.
