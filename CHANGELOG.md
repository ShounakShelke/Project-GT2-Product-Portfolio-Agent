# Changelog

## v0.2.0 - 2026-06-29

### Added
- **Neo4j Integration**: Complete integration of Neo4j Desktop as the primary Knowledge Graph system.
- **GraphRAG Endpoints**: New FastAPI routes for graph retrieval (`/graph/health`, `/graph/summary`, `/graph/search`, `/graph/neighborhood`, `/graph/sync`).
- **GraphPanel UI**: A live interactive Neo4j Knowledge Graph visualization interface in the React frontend.
- **Image Validation Script**: Automated Python script (`scripts/image_validator.py`) to validate all product images (broken URLs, duplicates, resolutions).
- **OEM Test Suite**: Automated testing script for Tata Motors, BharatBenz, Volvo, Atul Auto, Piaggio.

### Changed
- **UI/UX Revamp**: Upgraded React frontend to a minimalist Black & White theme using Framer Motion and TailwindCSS.
- **Chatbot First Experience**: The Chat interface is now the primary landing page upon launch.
- **Dashboard Refactor**: Converted the existing Dashboard into a comprehensive "About/Platform Overview" section.

### Fixed
- **State Cleanup**: Fixed stale chat storage clearing issues.

### Removed
- Static JSON-based mock graph viewer.

---
## [0.4.0] - 2026-06-22

### Product Portfolio Agent Upgrade
- **Tata Motors CV Special Handling**: Implemented bypass to avoid web search/crawling for Tata Motors CV. Uses the canonical local JSON (`TATA_MOTORS_CV.json`) directly for perfect data extraction and pipeline speedup.
- **Unified Category Normalization**: Added `data/taxonomy/product_categories.json` for standardized commercial vehicle categories (e.g., SCV, LCV, ICV, MCV, HCV, BUS_ELECTRIC).
- **Vehicle Classifier Update**: The `VehicleClassifier` now resolves categories automatically from taxonomy aliases and attributes, falling back to GVW-based deduction.
- **Data Model Improvements**: Extended `Product` and `PortfolioVehicle` models with `original_category`, `normalized_category`, `parent_category`, and `category_code`.
- **Alembic Migration**: Added migration `0002_add_normalized_category_fields` to update existing PostgreSQL schemas.

## [0.2.0] - 2026-06-22

### Portfolio Report v0.2 — Comparative Analysis & Sentiment Intelligence
- **Section 5 — Segment Comparison Assessment**: Each OEM's products are now automatically compared segment-by-segment against the Tata Motors CV baseline (payload, GVW, fuel/powertrain). Results rendered as a table inside the DOCX report.
- **Section 6 — Market & Sentiment Analysis**: Live sentiment gathered via Tavily search + Gemini analysis. Reports overall score, positive/negative themes, market opportunities, key risks, and competitive positioning for the target OEM.
- **Tata Motors CV Registry**: Added `backend/data/sources/companies/TATA_MOTORS_CV.json` as the internal CV baseline for all future segment comparisons.
- **Extended vehicle schema**: `PortfolioVehicle` now includes `dimensions`, `battery_capacity`, `key_specifications`, `confidence_score`, and `last_updated_timestamp` fields.
- **New Pydantic models**: `SegmentComparison` and `MarketSentiment` added to `backend/app/schemas/research.py`; `PortfolioReport` updated accordingly.
- **`portfolio_intelligence.py`**: New methods `_generate_tata_segment_comparison()` and `_generate_market_sentiment()` wired into the report assembly pipeline.

### Activity Log Improvements
- **8-step pipeline progress**: Activity log now emits numbered steps `[1/8]`–`[8/8]` during portfolio generation (registry resolve → source discovery → fetch → extraction → validation → assembly → DOCX render).
- **Timing metrics**: Per-phase and total pipeline time emitted to the log on completion.
- **Error propagation**: Errors from preview/DOCX APIs are now logged with full messages before re-throwing.

### UI — Portfolio Panel
- **Step-by-step progress UI**: Replaced flat progress bar with a live step list showing icons (✓ done, spinner active, circle pending) and percentage.
- **Scrollable report table**: The "View Report Preview" inline table is now fully `overflow-x-auto` so all columns are accessible without text wrapping.
- **Wider panel**: Panel width increased to 600 px to better accommodate the expanded table.
- **Enter key support**: Pressing Enter in the company name field now triggers generation.
- **Alternating row colours** in preview table for readability.

### UI — Activity Log Panel
- **Proper text wrapping**: Log rows use a 4-column CSS grid (`time | level | source | message`); message column uses `break-words` so long lines wrap within the border instead of overflowing.
- **Row borders & background tint**: Each log row has a subtle bottom border and level-specific background tint (success = green, error = red, warn = amber).
- **Animated LIVE indicator**: Pulsing dot next to the LIVE badge.
- **Panel width**: 420 px for better readability.

---

## [0.1.0] - 2026-06-22

### Dynamic Source Registry
- Created a central JSON source registry at `data/sources/companies/` to maintain all company metadata, URLs, and specific vehicle paths.
- Added `CompanySourceLoader` (`app/extractors/source_loader.py`) to automatically ingest these files.
- Refactored `SourceAdapterRegistry` to prioritize URLs loaded from the registry and removed hardcoded OEM logic.

### Crawling Pipeline Integration
- Integrated `crawlee` and `pdfplumber` for structured web and PDF scraping.
- Created `CrawlerService` (`app/extractors/crawler.py`) for deep traversal of official domains, dealer sites, and brochure URLs.
- Implemented content hashing to track crawled pages and prevent redundant processing.

### Source Synchronization & Enrichment
- Created `SyncService` (`app/services/sync_service.py`) to orchestrate scraping based on registry definitions.
- Introduced confidence-based fusion: Official pages > Brochures > Dealer > Portals.
- Implemented stub logic for unit normalization and database insertion.

### Testing & Verification
- Unit and integration tests (pending implementation) will reside in `tests/test_crawler_pipeline.py`.
- Run manual sync verification using sample configurations like `euler_motors.json`.

