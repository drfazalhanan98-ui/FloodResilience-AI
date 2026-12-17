# Source Selection and Review Policy — RAG Foundation 1.2

## 1. Purpose

This policy governs which documents may enter the FloodResilience AI evidence corpus. The objective is not to maximize document count. It is to build a small, relevant, traceable, legally usable, and reviewable corpus for flood-risk awareness and resilience support in Pakistan, with an initial emphasis on Khyber Pakhtunkhwa.

## 2. Source priority

### Tier 1 — Official operational and government sources
- NDMA Pakistan: national disaster plans, guidelines, contingency plans, risk assessments, and post-event reports.
- PDMA Khyber Pakhtunkhwa: provincial policies, district risk material, impact assessments, and recovery/resilience reports.
- Pakistan Meteorological Department and Flood Forecasting Division: official meteorological and hydrological reports and historical flood documentation.
- Other competent government bodies when their mandate and document provenance are clear.

### Tier 2 — Intergovernmental and multilateral sources
- UNDRR, WMO, UN agencies, World Bank, Asian Development Bank, and other recognized institutions.
- Include only material with a clear method, geographic relevance, date, and reuse basis.

### Tier 3 — Peer-reviewed and academic sources
- Peer-reviewed research on flood exposure, vulnerability, preparedness, early warning, adaptation, recovery, and community resilience.
- Record journal, authors, year, DOI or stable URL, and access/license basis.
- Distinguish study findings from official operational guidance.

### Tier 4 — Local and community evidence
- University research, NGO assessments, community surveys, and district-level reports.
- Require identifiable authorship, research method, date, sampling/geographic scope, and permission or a valid reuse basis.
- Label qualitative or localized findings accurately; do not generalize them to all districts.

## 3. Exclusion or quarantine criteria

Do not add a document to the verified corpus when:
- its origin or issuing organization cannot be confirmed;
- the title, publication date, version, or content is materially inconsistent;
- the file is incomplete, corrupted, or unreadable;
- it duplicates another document without a reason to retain both;
- reuse rights are unknown or do not permit the intended processing and display;
- it is an unverified social-media post, unattributed image, rumor, or copied text;
- it contains live warning information that has expired or cannot be time-stamped and clearly labelled.

A document with uncertain rights may be recorded as a candidate, but must not be copied into the repository or indexed until its permitted-use basis is established.

## 4. Human review checklist

For every individual document, the reviewer must check:
1. Source URL resolves to the issuing organization or a traceable repository.
2. Full title, issuer/author, publication date/year, and version match the document.
3. Document is complete and readable; scanned documents are flagged for OCR review.
4. Geographic scope is explicit and relevant to the intended question.
5. Document type and language are recorded.
6. License, public-domain status, or written permission is documented.
7. Any superseded or historical status is recorded.
8. Page-level references can be retained for passages used in answers.
9. Sensitive or operationally hazardous content is flagged for specialist review.
10. Reviewer identity and review date are recorded.

## 5. Status model

- `candidate_portal`: a potentially useful source portal; no individual document has been approved.
- `not_collected`: the individual source document has not been downloaded or ingested.
- `unverified`: a document has been acquired but not reviewed.
- `reviewed`: identity and bibliographic details have been checked.
- `verified`: source identity, content, citation metadata, geographic relevance, and permitted-use basis have been checked.
- `restricted`: not eligible for public-facing retrieval or display.

The existing document registry remains authoritative for document-level retrieval eligibility. A portal being listed in the source catalog does not make its documents verified.

## 6. Retrieval eligibility

A document may enter the production retrieval index only when its registry record is marked `verified` and its license status is one of:
- `open_access`
- `public_domain`
- `permission_granted`

The registry's eligibility function remains the enforcement gate. Do not bypass it during indexing.

## 7. Historical versus live information

Historical flood reports, research publications, and policy documents may support background explanations and lessons learned. They must not be presented as current rainfall forecasts, river levels, warnings, evacuation orders, or emergency instructions. Live operational information requires a separate time-aware integration with the responsible authority and explicit update timestamps.

## 8. Initial collection scope

For the first corpus, aim for a compact, high-quality collection:
- national disaster-management and flood guidance;
- KP disaster risk reduction policy and relevant provincial/district assessments;
- official annual flood reports;
- selected Pakistan-relevant disaster-risk frameworks and datasets;
- a small set of peer-reviewed studies on community vulnerability, preparedness, and resilience in flood-prone areas.

Do not set a target document count before reviewing relevance and reuse rights.

## 9. Catalog and audit trail

Candidate portals are tracked in `source_catalog.json`. Approved individual documents are tracked in `registry.json`. Preserve the original source URL, acquisition date, file checksum where feasible, reviewer, review date, and any version/supersession notes. Never invent missing metadata.
