# DRAF Changelog

This changelog is updated for each implementation prompt so project status stays traceable.

## 2026-06-15 - Phase 4/5 DRAF Quality and Procurement Upgrades

- **Orchestrated 16-Stage Pipeline** (`research_agent.py`): Fully wired the 16-stage pipeline (Stages 0-16) to systematically route classification, planning, reading, extraction, recovery, validation, conflict resolution, persistence, and analysis.
- **Enhanced Planning & Facets** (`planner.py`): Added multi-facet intent routing (comparison, product, oem, procurement, fleet_planning, market_intelligence, portfolio) and query-specific required section/field planning.
- **Improved Field Recovery Agents** (`recovery.py`, `gvw_recovery.py`): Added `RecoveryOrchestrator` to coordinate recovery agents. Implemented GCW/GTW weight recovery in `GVWRecoveryAgent` and enhanced `PayloadRecoveryAgent` to derive payload capacities from weights.
- **Robust Conflict Resolution** (`conflict_resolution.py`): Implemented a weighted resolution matrix across source confidence tiers, including stale-winner detection and alternate fact retention.
- **Advanced Decision & Procurement Analysis** (`decision.py`, `procurement_analysis.py`, `competitive_analysis.py`): Added multi-axis procurement scoring, EV recommendation battery guards, direct competitor identification mapping, and automated SWOT advantages/disadvantages extraction.
- **Knowledge Graph Extension** (`knowledge_graph.py`): Restored `owns` and `supports` relationships alongside `manufactures` and `used_for` to ensure seamless integration and test compliance.
- **Validation & Upcoming Models** (`upcoming_model.py`): Upgraded name extraction to filter out parent OEM names from product candidate listings.
- **Verification**: Verified 100% test suite execution (49 passed, 1 skipped) and created exhaustive documentation guides.

## 2026-06-13 - Phase 3 Persistent Intelligence Layer Progress

- Added additive Phase-3 SQLite ORM models for OEM records, product variants, product fact history, product source history, product images, upcoming models, source conflicts, admin reviews, ingestion jobs, and portfolio report snapshots.
- Extended `ProductRegistryService` beyond thin product rows so validated products can persist facts, source provenance, categories, image metadata, review triggers, recommendation baseline scores, upcoming model records, ingestion job records, observability metrics, and portfolio report snapshots.
- Kept chatbot and Portfolio Generator on the shared registry path: research upserts validated products and portfolio preview/DOCX read from the registry with a shared bootstrap only when the registry is empty.
- Added source-tier filtering for portfolio source display so portfolio outputs show Tier 1/Tier 2 sources while Tier 3/4/5 evidence remains internal enrichment.
- Added a confidence summary contract for portfolio reports: total products, field completion, payload coverage, image coverage, Tier 1 evidence count, missing payload count, and missing GVW count.
- Added navigation/menu pollution guards so values such as About Us, Contact Us, Media Center, News, Investor Relations, Careers, CSR, Press Release, and View More menus are rejected before storage.
- Added conflict-resolution scaffolding and source-conflict persistence for accepted/rejected fact values.
- Added admin endpoints for ingestion jobs, review queue decisions, and observability metrics.
- Added source-adapter framework stubs for OEM, government, commercial vehicle, and dealer/distributor sources.
- Added `UpcomingModelAgent` to keep future-product extraction separate from generic news scraping.
- Adjusted chatbot recommendation scoring so SCV/LCV/last-mile products are penalized for long-haul fleet operations.
- Updated all Markdown documentation plus `agent.md` and project progress report deliverables for the Phase-3 implementation status.
- Fast verification target: compile and selected focused tests only; full backend/frontend verification remains recommended after long-running API tests are optimized.

## 2026-06-11 - Enterprise Portfolio Intelligence Documentation Status

- Added `POST /portfolio/preview` for grouped portfolio catalogue preview data while keeping `/portfolio/docx` as the downloadable Word report endpoint.
- Added category-wise portfolio reporting for SCV, LCV, ICV, MCV, HCV, Bus, EV, and Other sections.
- Updated the Portfolio Generator so OEM name and document state stay fixed while the grouped preview and DOCX column controls scroll.
- Added structured portfolio schemas for grouped categories, vehicles, field provenance, image evidence, trust scores, and upcoming models.
- Added a tiered source/trust model across official OEM, government, commercial vehicle, dealer/distributor, and LLM-assisted recovery layers.
- Added Google CSE image-search support, Tavily image candidate parsing, YouTube thumbnail parsing, and a Gemini Vision validation hook for product-specific images.
- Tightened Upcoming Models extraction to reject random news, old launches, generic ARAI text, workshops, marketplace text, and source-site navigation.
- Added Groq validation/cleanup for future product candidates when live Groq is configured.
- Added PDF extraction support through PyMuPDF with safe fallback when the local runtime does not have `fitz` installed.
- Updated Markdown documentation to separate current implemented capabilities from the enterprise production roadmap: source-specific extractors, persistent fact storage, conflict resolution, admin review, continuous ingestion, observability, and service-oriented deployment remain next-stage work.
- Verified backend `python -m pytest`: 42 passed, 1 skipped.
- Verified frontend `npm run build`: passed after allowing Vite/esbuild to spawn its worker.

## 2026-06-10 - Report Timestamp And Answer Label Cleanup

- Removed the visible confidence-label section from chatbot answers.
- Removed the visible confidence-label section from generated portfolio DOCX reports.
- Added `Report Date & Time` above the generated portfolio table in `DD/MM/YY HH:MM` format.
- Updated tests, docs, and the DOCX implementation report for the new visible output contract.

## 2026-06-10 - Final Chatbot And Portfolio Intelligence Upgrade

- Changed chatbot answers to the research-agent contract with sources kept only in the dedicated Sources panel/payload.
- Removed source URL lists, source metadata, OCR-like source dumps, and old conclusion/source sections from chatbot answer bodies.
- Extended live research prompts and cleanup so Tavily/Firecrawl discovery and Gemini/Groq synthesis produce business-facing analyst prose.
- Strengthened portfolio DOCX output to keep only the final eight requested columns and to place Upcoming Models after the product table.
- Removed Source Created, Last Updated, and Discovery Date sections from DOCX/UI-facing report output.
- Improved portfolio image handling so reports do not print no-image placeholder text and temporary image files are cleaned after DOCX save.
- Kept category/portfolio/company rows rejected so only actual vehicle products appear in portfolio tables.
- Updated tests and documentation for the final Deep Research Agent behavior.

## 2026-06-09 - Portfolio Generator And Provider Env Wiring

- Added ignored root `.env` support for Tavily, Firecrawl, Gemini, and Groq provider configuration.
- Extended backend settings so provider keys can be loaded from either the backend working directory or the project root.
- Added safe `/health` provider readiness metadata that reports configured/not-configured status without returning secret values.
- Replaced the right-side operations tracker in the frontend with a Portfolio Generator workspace.
- Updated left terminal coloring to distinguish search, discovery, extraction/validation, portfolio/report generation, and error states.
- Updated current project documentation to reflect the active UI, env configuration, API shape, and verification status.
- Added a DOCX implementation report for the requested tabular status format.

## 2026-06-09 - Separate DOCX Portfolio Generator And Score Removal

- Removed score-based reporting from the app, API report payload, frontend components, tests, and Markdown docs.
- Added `POST /portfolio/docx`, a separate backend endpoint that runs portfolio discovery/extraction and returns a Word document.
- Updated the Portfolio Generator so it no longer posts generated prompts into chatbot; it now shows document view/download actions after generation.
- Added Vahan Dashboard as a government source alongside official OEM evidence.
- Made chatbot answers more structural in the initial implementation; this was later replaced by the final answer-only visible contract.
- Updated the generated portfolio DOCX table to match the requested columns: image, name, application, price, payload, GVW, passengers, and range.
- Verified backend tests and frontend production build after the update.

## 2026-06-09 - Column CRUD And Provider-Backed Chatbot

- Replaced the static right-panel DOCX column list with column CRUD controls for adding, editing, and deleting report columns.
- Extended `POST /portfolio/docx` so custom column selections are sent from the UI and used in the generated Word report.
- Added live chatbot research support through Tavily and Firecrawl search, followed by Gemini synthesis with Groq fallback.
- Introduced an interim structured chatbot answer contract; this was later replaced by the final answer-only visible contract.
- Enabled live provider use for normal app runs while keeping automated tests deterministic.

## 2026-06-09 - Shared System Log Channels

- Routed Portfolio Generator backend activity into the left `draf-system.log` terminal.
- Added log channels so chatbot and portfolio generator messages render as separate color groups.
- Kept the terminal LIVE indicator active while either chatbot research or portfolio DOCX generation is running.
- Added explicit stopped/error log lines for chatbot stream errors, chatbot request failures, and portfolio generation failures.

## 2026-06-10 - Portfolio DOCX Images And Filled Cells

- Replaced image lookup text in generated portfolio reports with embedded DOCX image media.
- Added live image discovery through the configured search provider, with a deterministic generated image fallback when no usable vehicle photo is available.
- Added image cache metadata sidecars for generated/downloaded portfolio assets.
- Expanded DOCX column mappings for product family, segment, GCW/GTW, powertrain, battery, charging, power, torque, dimensions, launch status, and source links.
- Changed missing field handling so report cells are explicitly populated with verified-source availability status instead of blank or old placeholder text.
- Added regression coverage to verify embedded media and filled portfolio table cells.

## 2026-06-10 - Volvo Source Date Metadata

- Added source date fields for published and last-updated dates in `DD/MM/YY` format for backend metadata.
- Updated the Volvo FM Electric source title to `Volvo FM Electric Product Page`.
- Added Volvo FM Electric source metadata: published `11/10/24`, last updated `30/05/25`.
- Updated the frontend source cards to display published and last-updated dates when present; this display was later removed from UI-facing report output.
- Added backend regression coverage for the Volvo source metadata in API responses.

## 2026-06-10 - Portfolio Price Payload And Image Intelligence

- Removed generated placeholder images from portfolio DOCX output.
- Changed image handling to download validated vehicle images into a temporary directory, embed them in the DOCX, and clean up temporary image files after save.
- Added no-image status text when no acceptable image is discovered.
- Added price formatting and an explicit `Not Publicly Available` status when no price is found.
- Added payload derivation from GVW and kerb/unladen/tare weight when explicit payload evidence is unavailable.
- Expanded default portfolio columns to image, name, application, price, payload, GVW, range, powertrain, source quality, and source links.
- Added report-side metadata JSON for field provenance beside each generated DOCX.

## 2026-06-10 - Final Portfolio Report Quality Upgrade

- Enforced the final eight-column portfolio report table: image, name, application, price, payload, GVW, passengers, and range.
- Filtered portfolio/category/company/business-unit rows from DOCX vehicle tables.
- Cleaned business-facing price and payload cells so they no longer show source-type, unknown, or derivation labels.
- Hardened source date extraction support; UI-facing DOCX date lines were later removed by the final intelligence upgrade.
- Hardened Tavily, Firecrawl, Gemini, Groq, and portfolio parser response handling before `.get()` access.
- Updated out-of-scope chatbot responses to explain DRAF's commercial-vehicle focus and suggest relevant alternatives.
- Improved loose commercial-vehicle query routing for phrases such as `best tata truck`.
