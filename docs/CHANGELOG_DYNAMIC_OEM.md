# Changelog - Dynamic OEM Ingestion & Recovery Engine

All tasks scheduled for today have been fully executed. The system is no longer bound to a restricted manufacturer dictionary.

## [Phase 10.1 Updates] - 2026-06-17

### Added
- **Light NLP Entity Extractor:** Configured an initial parsing layer inside `query_router.py` to identify unknown string entities as valid target OEMs.
- **Dynamic Domain Discovery Hook:** Created a pipeline state that triggers live Tavily sweeps when an unknown brand name bypasses local registry caches.
- **Batched Field Recovery Requestor:** Unified individual missing-data prompts into a single bulk inference payload sent to the Gemini API, maximizing completion speed.
- **TieredScraperMixin:** Added `backend/app/utils/scraper_utils.py` to provide centralized web scraping capabilities via Tavily and Firecrawl, enabling `PayloadRecoveryAgent` to execute live tiered searches with built-in timeouts.
- **Chatbot Routing Interception:** Upgraded `research_agent.py` to seamlessly route chatbot queries through the new `MultiTierRecoveryPipeline` before emitting final responses.
- **Validation Diagnostics Suite:** Engineered a strict evaluation suite (`test_dynamic_discovery.py`) designed to assert constraints against 5 external CV providers (Jupiter Wagons, Chanje Energy, Mytrah Mobility, Hyzon Motors, Wrightbus).

### Changed / Improved
- **Passenger Allocation Protocols:** Upgraded default cabin layout heuristics. Day and sleeper truck cabs now correctly initialize to `Driver + 1` instead of failing to `N/A`.
- **Payload Formula Guardrails:** Hardcoded fallback verification using the equation: `Payload = GVW - Kerb Weight` within `gvw_recovery.py`.
- **Olectra Greentech Exception Handling:** Patched the validation engine to prevent bus model dimensions from being erroneously dropped as navigation menu noise.
- **Bounds Validation Checks:** Improved the `ValidityTester` to assert strict structural sanity rules (e.g. `Payload ≤ GVW`).

### Fixed
- Fixed a bug where any manufacturer entity missing from the initial 34 hardcoded system schemas aborted execution with an out-of-bounds error.
