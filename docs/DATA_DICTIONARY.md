# Master Data Dictionary and Data Standards

## Purpose
All data must be traceable, interpretable, geographically referenced, time-stamped, and accompanied by source and quality metadata.

## Core entities
| Entity | Purpose |
|---|---|
| Administrative Unit | Country, province/region, district, sub-district, or official unit |
| Community Profile | Descriptive information about a settlement/community |
| Hazard Event | Documented hazard occurrence |
| Community Assessment | Time-bounded assessment for a defined community and hazard |
| Indicator Observation | Value with unit, date, method, and source |
| Data Source | Registry of datasets, documents, institutions, and collection methods |
| AI Output | Generated interpretation with inputs, model, timestamp, and review status |

## Geographic hierarchy
Use stable identifiers for country, first-level, second-level, third-level, and community units. Names are labels and may change; identifiers should not be derived solely from names. Record boundary source, version, date, and coordinate reference system.

## Hazard taxonomy
| Code | Hazard |
|---|---|
| FLD | Flood (general) |
| RIV | Riverine flood |
| FLS | Flash flood |
| URB | Urban flood |
| LND | Landslide |
| EQK | Earthquake |
| DRO | Drought |
| HTW | Heatwave |
| STW | Severe storm |
| OTH | Other documented hazard |

## Indicator groups and example codes
| Group | Example codes |
|---|---|
| Hazard | HAZ_FL_INT, HAZ_FL_DEP, HAZ_FL_DUR, HAZ_FL_FRQ, HAZ_RAIN_INT |
| Exposure | EXP_POP, EXP_HH, EXP_BLD, EXP_AGR, EXP_INF |
| Social vulnerability | SOC_POV, SOC_AGE, SOC_CHD, SOC_DIS, SOC_FHH, SOC_LIV |
| Physical vulnerability | PHY_HOU, PHY_DMG, PHY_MAT, PHY_INF, PHY_ROAD |
| Services | SRV_WAT, SRV_SAN, SRV_HEA, SRV_ELE, SRV_EDU, SRV_COM, SRV_TRA |
| Livelihood | LIV_AGR, LIV_LST, LIV_EMP, LIV_BUS, LIV_INC, LIV_REC |
| Resilience capacity | RES_PRE, RES_EWA, RES_EVC, RES_ORG, RES_INS, RES_RCV, RES_SUP |

Codes are identifiers, not complete definitions. Each deployed indicator needs a definition, unit, numerator/denominator where applicable, reference population, collection method, directionality, and quality rules.

## Measurement types
Permitted types include count, percentage, ratio, currency, area, distance, duration, physical measurement, ordinal scale, composite index, category, and text. A number from 0 to 100 is not automatically a percentage. Percentage observations require numerator, denominator, reference population/area, and calculation method.

## Missingness
Use explicit reasons: unknown, not_collected, not_applicable, not_reported, withheld, unavailable. Never substitute zero for missing information. Zero is valid only when the measurement process supports it.

## Verification status
Use simulated, user_submitted, unverified_external, verified, and validated. Verification and methodological validation are different: a source can be authentic while its measurement method remains unsuitable or unvalidated for a particular analysis.

## Required observation metadata
Each observation should include unique ID, geographic/community ID, hazard and indicator codes, value, measurement type, unit, reference period or date, collection method, source reference, verification status, missingness reason where relevant, spatial reference where relevant, and notes/limitations. Dates should use ISO 8601.

## Initial logical datasets
Recommended datasets: administrative_units, communities, hazard_events, assessments, indicators, data_sources, and ai_outputs. CSV and GeoJSON are suitable for the initial prototype; PostgreSQL/PostGIS may be introduced as scale and multi-user requirements grow.

## Legacy prototype compatibility
The demonstration fields flood_exposure, social_vulnerability, and essential_services_need are 0–100 prototype assessment scores. Do not relabel them as measured percentages without supporting documentation. Do not calculate affected households or damaged houses by multiplying household counts by these scores. Do not equate service-need scores with verified service failure. Do not interpret livelihood indicators as monetary losses unless currency values and methods are documented.

## Data quality
Assess completeness, accuracy, consistency, validity, timeliness, uniqueness, geographic accuracy, representativeness, and traceability. Display material limitations to users.
