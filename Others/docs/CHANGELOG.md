# Changelog

All notable changes to the Profolio Portfolio Project will be documented in this file.

---

## [Unreleased] - 2026-07-27

### Overview
**GT2 Agent Architecture Consolidation** — Complete migration from a fragmented **27+ agent architecture** to a streamlined **8-agent "Retrieval-First, LLM-Last" GraphRAG system**.

### Added

#### Core Infrastructure
- **`core/token_schema.py`** — Pydantic `TokenEvent` and `TokenUsage` models. Every LLM/API call now produces a typed, serialisable event record with input tokens, output tokens, cost, model name, provider, agent name, and session ID.
- **`core/token_budget.py`** — `TokenBudgetManager` with configurable per-user soft limits (80% → warning) and hard limits (100% → auto-refusal). Auto-routing to cheaper models on soft-limit breach.
- **`core/token_tracker.py`** *(rewrite)* — Replaced the SQLite-only tracker with a fully in-memory + JSONL export tracker that integrates with the new `TokenBudgetManager` and `TokenEvent` schema. Now tracks every agent's usage across models in a single audit log.
- **`docs/token.md`** — Documentation explaining token tracking architecture, budget configuration, and dashboard export format.

#### Neo4j / Knowledge Graph
- **`retrieval/cypher_templates.py`** — Library of pre-validated, parameterised Cypher query templates: entity lookup, 1-hop/2-hop neighbours, competitor products, products by category/fuel, dealer network by region, specs aggregation, and document search by product. All queries use named parameters to prevent injection.
- **`knowledge/schema.py`** — Explicit schema definition for all 18 node labels (`OEM`, `Product`, `Category`, `FuelType`, `Market`, `Region`, `Dealer`, `Competitor`, `Specification`, `Application`, `CustomerSegment`, `Document`, `Source`, `Technology`, `Regulation`, `Component`, `Supplier`, `Feature`), all relationships, and an async `enforce_schema()` function that creates UNIQUE constraints and indexes on startup.

#### Weekly Update Pipeline
- **`services/sync_service.py`** *(rewrite)* — Replaced the crawler-oriented `SyncService` with a new `SyncOrchestrator` that accepts structured weekly batches, logs success/error counts, and delegates ingestion to `KnowledgeSyncService` with full conflict detection and rollback hooks.
- **`tasks/weekly_update.py`** — APScheduler cron job (`0 2 * * 0` — every Sunday at 2 AM). Fetches OEM data sources, passes them to `SyncOrchestrator.run_weekly_sync()`, and logs audit results. Integrates with `KnowledgeSyncService` for incremental Neo4j upserts and JSON sync.

#### Consolidated Agents (8 total)
- **`agents/orchestrator.py`** *(rewrite)* — Merged `query_router.py`, `planner.py`, `validation.py`, `product_validation.py`, `conflict_resolution.py`, and `Chatbot_v2/agents/query_planner.py` into a single agent with confidence gates (80% / 95%), token enforcement, progress emission, and retry logic.
- **`agents/discovery.py`** *(rewrite)* — Merged `crawler_agent.py`, `oem_discovery_agent.py`, `research_agent.py` (v1 + v2) into a single parallel-search agent with freshness caching and summarisation-before-LLM.
- **`agents/analysis.py`** *(rewrite)* — Merged `competitive_analysis.py`, `procurement_analysis.py`, and `validation_agent.py` into a single intent-driven analysis engine supporting benchmarking, procurement, and deep reasoning.
- **`agents/report.py`** *(rewrite)* — Merged `report_agent.py`, `report.py`, `formatter_agent.py`, and `portfolio_agent.py` (v2) into a single formatter with Portfolio-Flash (max 3 tables) and Portfolio-Max (max 10 tables) modes plus DOCX export.
- **`agents/knowledge_graph.py`** *(new)* — Dedicated agent for Neo4j schema enforcement, weekly update orchestration, incremental upserts, and rollback support.
- **`agents/monitoring.py`** *(new)* — Reads `TokenTracker` events, calculates cost/token totals, checks alert thresholds, and exports JSON for the Admin Dashboard.
- **`agents/utility.py`** *(new)* — Health checks for external dependencies, standard WebSocket progress message formatting, and unified error handling.

#### Database Migration
- **`scripts/migrate_json_to_neo4j.py`** — One-time async migration script. Reads all JSON files from `Profolio Vault/knowledge`, uses `MERGE` Cypher to upsert nodes into Neo4j with zero duplicates, and prints a node count validation report at the end.

#### Web Search
- **`services/search_service.py`** — `ParallelSearchService` using `asyncio.gather` for concurrent Tavily (primary) + Google CSE (fallback 1) + Bing (fallback 2) searches. Includes URL-based deduplication and source-priority relevance ranking.

#### Frontend Components
- **`components/chat/PortfolioModeToggle.tsx`** — Session-persisted toggle button in the chat input bar for switching between Portfolio-Flash and Portfolio-Max report modes.
- **`components/chat/ProgressTracker.tsx`** — WebSocket listener component that renders real-time stage-by-stage progress from the Orchestrator Agent.
- **`components/chat/TokenDashboard.tsx`** — Admin dashboard card showing total events, total tokens, estimated cost, and active budget alerts with live API polling.

### Changed
- **Agent count**: 27+ fragmented agents → **8 consolidated agents**
- **Retrieval priority order**: In-memory cache → Neo4j → JSON → Cypher templates → Validated LLM Cypher → Web search → LLM reasoning
- **`services/sync_service.py`**: Completely replaced the crawler-based sync with a knowledge-graph-aware sync orchestrator
- **`agents.md`**: Fully rewritten to document all 8 agents, their responsibilities, merged sources, and the complete pipeline flow

### Removed
- Redundant agents deprecated (logic merged upstream):
  - `crawler_agent.py` → `discovery.py`
  - `oem_discovery_agent.py` → `discovery.py`
  - `research_agent.py` (v1 + v2) → `discovery.py`
  - `competitive_analysis.py` → `analysis.py`
  - `procurement_analysis.py` → `analysis.py`
  - `validation_agent.py` → `analysis.py`
  - `report_agent.py` → `report.py`
  - `formatter_agent.py` → `report.py`
  - `portfolio_agent.py` (v2) → `report.py`
  - `query_router.py` → `orchestrator.py`
  - `planner.py` → `orchestrator.py`
  - `validation.py` → `orchestrator.py`
  - `product_validation.py` → `orchestrator.py`
  - `conflict_resolution.py` → `orchestrator.py`
  - `query_planner.py` (v2) → `orchestrator.py`

### Why This Change?
The previous architecture had grown to 27+ loosely-coupled micro-agents with overlapping responsibilities, inconsistent token accounting, and no centralised confidence gate. Key problems solved:
1. **Token waste** — multiple agents calling LLMs for the same sub-task → now one agent with pre-LLM summarisation
2. **No confidence control** — any query triggered web searches even when Neo4j had the answer → now gated at 80%/95%
3. **Fragmented sync** — crawled data written inconsistently across Neo4j, JSON, and SQLite → now a single `KnowledgeSyncService` handles all three
4. **No cost visibility** — no per-agent, per-session token tracking → now every call is logged with full metadata

---

## [Unreleased] - 2026-07-23
### Added
- **Token Tracker System**: Frontend Token Tracker Card and Backend SQLite tracking for LLMs and Web Searches.
- **Enterprise Retrieval Engine**: Cypher generation, Cache lookup, JSON/SQLite fallback, and Confidence calculation.
- **Context Builder**: Compresses and ranks relevance of retrieved facts.
- **Knowledge Sync Service**: Crawler writes to Sync Service to propagate to Neo4j, JSON, and SQLite.
- **Freshness Engine**: Timestamp validation and No Duplicate Research Policy.
- **Dynamic Prompt Manager**: Model routing to Portfolio-Flash, Portfolio, and Max tiers.
- **Live Agent Pipeline UI**: Frontend UI to track intent, retrieval, and generation steps.

### Changed
- Transitioned to a **Minimal Agent Architecture** (Orchestrator, Discovery, Retrieval, Knowledge, Analysis, Portfolio, Report).
- Renamed portfolio models to `Portfolio-Flash`, `Portfolio-Flash(Max)`, `Portfolio`, and `Portfolio(Max)`.

### Removed
- 18+ redundant micro-agents from previous versions.

## [Unreleased] - 2026-07-21
### Added
- Complete folder restructuring (`Agents`, `Core`, `Models`, etc.).
- Obsidian Knowledge Graph generation via `scripts/build_obsidian_index.py`.
- Smart Context Retrieval (`RepositoryContextManager`) to optimize tokens.
- Answer Generation Engine (`AnswerFormatter`, `ResponseBuilder`, `AnswerStrategy`).
- Portfolio Modes (`Portfolio_V1`, `Portfolio_V1_MAX`, `Portfolio_V2`, `Portfolio_V2_MAX`).
- Output templates in `Prompts/templates/`.
- Comprehensive documentation (`ARCHITECTURE.md`, `OBSIDIAN_GUIDE.md`, etc.).

### Changed
- Centralized LLM management.
- Improved context passing by using localized markdown parsing instead of full repo.

### Improved
- Significantly reduced token cost through Obsidian knowledge indexing and intelligent retrieval.
- Cleaner repository architecture.

### Fixed
- Circular dependencies mitigated by separating business logic from models and core retrievers.

### Migration Notes
- All existing logic should be moved into the new folder structure. Backwards compatibility is maintained at the API boundary, but internal imports will need updates.
