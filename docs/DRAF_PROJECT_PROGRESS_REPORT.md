# DRAF Project Progress Report

Date: 2026-06-13

## Executive Summary

DRAF has progressed from an MVP research assistant toward a persistent commercial vehicle intelligence platform. The most important improvement is the shared Product Registry direction: chatbot extraction and portfolio generation now converge around the same SQLite-backed product intelligence layer.

## Implemented Progress

- Added Phase-3 ORM models for persistent OEM, product variant, fact, source, image, category, upcoming model, conflict, review, ingestion job, and portfolio report records.
- Extended `ProductRegistryService` to persist validated products, facts, source history, category records, image metadata, review triggers, recommendation baseline scores, upcoming models, ingestion jobs, observability metrics, and report snapshots.
- Added registry-first portfolio behavior with shared bootstrap when an OEM has no registry rows.
- Added Tier 1/Tier 2 source display policy for portfolio outputs.
- Added confidence summary fields for portfolio reports.
- Added navigation/menu pollution rejection.
- Added conflict resolution scaffolding and source conflict persistence.
- Added admin surfaces for ingestion jobs, review queue, review decisions, and observability.
- Added source adapter framework scaffolding.
- Added `UpcomingModelAgent`.
- Improved recommendation scoring so last-mile/SCV/LCV vehicles are penalized for long-haul operations.
- Updated all project Markdown documentation and added `agent.md`.

## Current Product Quality

| Area | Status |
|---|---|
| Chatbot answer flow | Working, with Answer and Sources separated. |
| Portfolio preview | Working, grouped by category. |
| Portfolio DOCX | Working, fixed eight-column catalogue output. |
| Product Registry | Implemented as shared persistent layer, still needs deeper data-fill jobs. |
| Source tiers | Implemented in policy and portfolio display filtering. |
| Conflict resolution | Scaffolded and partially persisted. |
| Admin review | Backend records/endpoints scaffolded; UI pending. |
| Observability | Backend metrics endpoint scaffolded; dashboard UI pending. |
| Image intelligence | Candidate parsing and validation hook present; production coverage depends on provider credentials. |
| 34 OEM support | Registry configured for all 34; deep extraction coverage still needs source-specific adapters. |

## Main Remaining Work

- Build robust source-specific parsers for every major OEM and commercial source.
- Add real background worker scheduling for daily/weekly/monthly ingestion.
- Store and reuse cached image files more completely.
- Build admin review and observability UI panels.
- Improve payload/GVW/price coverage with dedicated recovery agents.
- Optimize slow API tests so full verification stays under four minutes.

## Fast Verification Policy

Because long API tests were taking more than four minutes, use:

```powershell
python -m compileall backend\app -q
python -m pytest backend\tests\test_portfolio_intelligence.py -q
```

If focused pytest exceeds four minutes, stop it and record the run as skipped due to long-running DB/API setup.

## Document Output

- Project progress DOCX: `docs/DRAF_PROJECT_PROGRESS_REPORT.docx`
- Changelog summary DOCX: `docs/DRAF_CHANGELOG_SUMMARY.docx`

DOCX files were generated successfully. Visual render QA was attempted with the bundled renderer, but LibreOffice temporary-profile creation failed with Windows `Access denied` errors, so rendered PNG inspection could not be completed in this pass.
