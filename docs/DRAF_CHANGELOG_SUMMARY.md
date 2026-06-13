# DRAF Changelog Summary

Date: 2026-06-13

## Latest Phase-3 Update

- Added persistent intelligence-layer models for OEMs, variants, facts, sources, images, upcoming models, conflicts, admin reviews, ingestion jobs, and portfolio reports.
- Expanded `ProductRegistryService` into the shared knowledge layer for chatbot, portfolio preview, DOCX, ingestion, admin review, and observability.
- Added source-tier display policy for portfolio outputs.
- Added portfolio confidence summary.
- Added product/menu validation agents.
- Added conflict-resolution scaffolding.
- Added upcoming-model extraction agent.
- Added source adapter framework.
- Added admin endpoints for ingestion jobs, review queue, review decisions, and observability.
- Updated all Markdown docs and added `agent.md`.

## Verification Note

Fast verification is preferred because previous API-focused pytest commands exceeded the user's four-minute limit. Full test/build verification remains recommended after optimizing slow API/database tests.
