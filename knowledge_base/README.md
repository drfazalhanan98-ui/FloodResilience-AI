# FloodResilience AI knowledge base

This directory contains the curated-source registry and, when approved materials are added, the corresponding source documents.

## Current state

The registry currently contains one NDMA-issued post-monsoon infrastructure assessment record. It was inspected in a browser, but its reuse licence or written permission has not been established. Its status remains `reviewed` with `license_status: unknown`; it is **not eligible for ingestion or retrieval**. The PDF is not archived in this repository or indexed.

The source PDF is hosted on the PDMA Khyber Pakhtunkhwa portal. The issuing authority recorded in the registry remains the National Disaster Management Authority (NDMA), as identified on the report itself. Hosting location does not change the issuing organization.

## Add a source

1. Obtain the document from its issuing organization or another traceable source.
2. Check reuse terms before copying it into this repository. Record the applicable licence or permission basis.
3. Add one record to `registry.json`; do not guess missing bibliographic fields.
4. Keep the initial verification state as `unverified`.
5. A reviewer checks source identity, relevant content, publication details, geographic applicability, and page references before changing the state to `verified`.
6. Only `verified` records with `open_access`, `public_domain`, or `permission_granted` status, plus reviewer identity, review date, and permission evidence, are eligible for ingestion.

## Registry and ingestion workflow

The registry uses schema version `1.0`. The application validates records when loading or saving the registry. Ingestion resolves a record by its stable `document_id` and checks eligibility before reading a local file. It supports PDF, TXT, Markdown, and Markdown-extension files. Ingestion extracts content and adds file checksum and provenance metadata; it does not download URLs, establish permissions, or automatically add content to the vector index.

The stored `retrieval_eligible` field is descriptive only. Eligibility is computed from the verification, licence, reviewer, review-date, and permission-evidence fields and fails closed when any requirement is missing.

## Registry fields

Each record includes a stable `document_id`, title, issuing organization, publication year, source URL, document type, geographic relevance, language, licence status, and verification status. Optional reviewer, review date, local path, version, and notes may be added.

## Suggested source priorities

Prioritize official NDMA and PDMA Khyber Pakhtunkhwa publications, Pakistan Meteorological Department material, relevant provincial/district disaster plans, UN agencies, and peer-reviewed research. These are source targets, not documents already collected or verified.

Do not treat simulated dashboard data as documentary evidence. Do not add operational warning thresholds or evacuation instructions without authoritative source review.
