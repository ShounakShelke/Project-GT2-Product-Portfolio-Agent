# Profolio Agents Overview

The Profolio Project has been migrated from a fragmented **27+ agent architecture** into a **Minimal Agentic Architecture** of **8 consolidated agents**. This ensures lower latency, reduced LLM costs, and highly targeted task execution.

---

## Architecture at a Glance

```
User Query
    │
    ▼
┌─────────────────┐     Low Confidence
│  Orchestrator   │──────────────────────► DiscoveryAgent
│     Agent       │                              │
└────────┬────────┘                              │ (New Data)
         │ High Confidence (≥95%)                │
         ▼                                       ▼
   RetrievalEngine ◄──────────────── KnowledgeSyncService
   (Neo4j/JSON/Cache)                      │
         │                                 ▼
         ▼                         KnowledgeGraphAgent
   ContextBuilder                  (Schema + Upserts)
         │
         ▼
   AnalysisAgent   ◄── (complex intents only)
         │
         ▼
    ReportAgent
   (Flash / Max)
         │
         ▼
    MonitoringAgent ◄── (logs every step)
    UtilityAgent    ◄── (progress, health, errors)
```

---

## The 8 Consolidated Agents

### 1. Orchestrator Agent (`orchestrator.py`)
**Role:** The Brain / Router  
**Merged From:** `query_router.py`, `planner.py`, `validation.py`, `product_validation.py`, `conflict_resolution.py`, `Chatbot_v2/agents/query_planner.py` *(6 files → 1)*

**What it does:**
- Receives the natural language query and performs **Intent Detection** (comparison, procurement, lookup, etc.)
- Performs **Query Decomposition** to extract entity names, product names, and intent facets
- Routes extracted entities to the `RetrievalEngine` and checks the **Confidence Score**
  - `≥ 95%` → bypasses Discovery Agent entirely (graph is authoritative)
  - `< 80%` → triggers Discovery Agent to fill knowledge gaps
  - `80–94%` → proceeds to Analysis with partial confidence
- Enforces **Token Budget** via `TokenBudgetManager` before each LLM call
- Emits real-time **progress events** per stage (consumed by frontend WebSocket)
- Handles **retry logic** and **fallback routing** if a downstream agent fails

---

### 2. Discovery Agent (`discovery.py`)
**Role:** The Researcher / Crawler  
**Merged From:** `crawler_agent.py`, `oem_discovery_agent.py`, `research_agent.py` (v1), `Chatbot_v2/agents/research_agent.py` (v2) *(4 files → 1)*

**What it does:**
- Triggered when the Orchestrator's confidence gate drops below 80%
- Executes **parallel web searches** via `ParallelSearchService` (Tavily → Google CSE → Bing) concurrently using `asyncio.gather`
- Checks the **Freshness Engine** before any web crawl — if data is < 30 days old, returns cached result immediately (**No Duplicate Research Policy**)
- Summarises raw search results before passing to the LLM (reduces token consumption by ~50%)
- Sends validated discoveries into `KnowledgeSyncService` to propagate to Neo4j + JSON

---

### 3. Analysis Agent (`analysis.py`)
**Role:** The Thinker  
**Merged From:** `competitive_analysis.py`, `procurement_analysis.py`, `Chatbot_v2/agents/validation_agent.py` *(3 files → 1)*

**What it does:**
- Triggered for complex strategic queries that require reasoning beyond simple fact retrieval
- Handles **Competitive Benchmarking** — side-by-side comparisons with scoring across specs, price, range, payload, etc.
- Handles **Procurement Optimization** — recommends best-fit vehicles for a given fleet size, use case, or budget
- Handles **Deep Reasoning** — multi-hop inference across related entities in the knowledge graph
- Returns a structured analysis payload consumed by the Report Agent

---

### 4. Report Agent (`report.py`)
**Role:** The Formatter / Exporter  
**Merged From:** `report_agent.py`, `report.py` (v1), `Chatbot_v2/agents/formatter_agent.py`, `Chatbot_v2/agents/portfolio_agent.py` *(4 files → 1)*

**What it does:**
- Consumes the compressed context from the Analysis Agent (or directly from the Retrieval Engine for high-confidence queries)
- Generates output in two modes controlled by the frontend toggle:
  - **Portfolio-Flash** — concise, max 3 tables, ideal for quick lookups
  - **Portfolio-Max** — detailed, max 10 tables, full competitive analysis
- Sanitises Markdown output to prevent UI rendering issues (unclosed tags, malformed tables)
- Exports downloadable **DOCX** artifacts on demand

---

### 5. Knowledge Graph Agent (`knowledge_graph.py`)
**Role:** The Graph Manager  
**Merged From:** New (parts pulled from `kg_manager.py`) *(new agent)*

**What it does:**
- Enforces the **Neo4j Schema** at startup — creates unique constraints and indexes for all node labels (`OEM`, `Product`, `Dealer`, `Specification`, etc.)
- Orchestrates the **Weekly Update Pipeline** — triggers `SyncOrchestrator.run_weekly_sync()` on the APScheduler cron schedule
- Handles **Incremental Upserts** via `MERGE` Cypher commands (no duplicates, no full deletes)
- Detects **conflicts** (two sources disagreeing on a spec) — newer timestamp wins by default
- Initiates **JSON Sync** after every Neo4j commit to keep the file-based fallback in sync
- Supports **rollback** — if a batch fails mid-way, the partially-written nodes are flagged for retry

---

### 6. Monitoring Agent (`monitoring.py`)
**Role:** The Observer  
**Merged From:** New *(new agent)*

**What it does:**
- Reads all `TokenEvent` records from the `TokenTracker` in real-time
- Calculates **total tokens**, **total cost (USD)**, and **event counts** across all models, agents, users, and sessions
- Checks **alert thresholds** (e.g., daily cost > $100)
- Exports **dashboard-ready JSON** for the Admin Token Dashboard frontend component
- Provides the data layer for daily/weekly/monthly cost projections

---

### 7. Utility Agent (`utility.py`)
**Role:** The Helper  
**Merged From:** New *(new agent)*

**What it does:**
- Performs **Health Checks** for all external dependencies (Neo4j, LLM providers, Search APIs)
- Formats **WebSocket progress messages** in a standard schema consumed by the `ProgressTracker` frontend component
- Provides **standardised error handling** — wraps exceptions with context and returns structured error payloads
- Manages **cache invalidation** requests across the Freshness Engine

---

### 8. (Embedded) Token Tracker (`core/token_tracker.py`)
**Role:** The Accountant  
**Merged From:** Previous SQLite-only tracker *(upgraded in place)*

**What it does:**
- Called by every agent before and after each LLM/API call
- Logs `TokenEvent` records: model name, provider, agent name, input tokens, output tokens, cost, session ID
- Checks `TokenBudgetManager` — emits a warning at **80%** of budget; **refuses** the call at **100%**
- Auto-routes to a cheaper model when the soft limit is hit (configurable per user tier)
- Exports a full event log as JSONL for audit purposes

---

## How All 8 Agents Work Together (Full Pipeline)

| Step | Agent | Action |
|------|-------|--------|
| 1 | **Orchestrator** | Detects intent, decomposes query into entities |
| 2 | **Orchestrator** | Calls RetrievalEngine → Neo4j → JSON → Cache |
| 3 | **Orchestrator** | Evaluates Confidence Score (80 / 95 gates) |
| 4 | **Discovery** | (if <80%) Parallel search + freshness check + sync |
| 5 | **KnowledgeGraph** | Upserts new data into Neo4j + JSON |
| 6 | **Analysis** | (complex intents) Benchmarking / procurement / reasoning |
| 7 | **Report** | Formats Flash or Max output with table limits |
| 8 | **Monitoring** | Logs all token events, checks budgets, exports metrics |
| 9 | **Utility** | Sends progress events to frontend WebSocket throughout |

### Example: "Compare Tata Ace EV vs Mahindra Jeeto"

1. **Orchestrator** decomposes → `["Tata Ace EV", "Mahindra Jeeto", "Compare"]`
2. **RetrievalEngine** hits Neo4j → Ace EV found (confidence 100%), Jeeto missing (confidence 0%) → average **50%**
3. **Orchestrator** triggers **DiscoveryAgent** (confidence < 80%)
4. **DiscoveryAgent** runs parallel search → finds Jeeto specs from OEM site → summarises
5. **KnowledgeSyncService** upserts Jeeto into Neo4j and JSON
6. **KnowledgeGraphAgent** confirms schema constraints are met
7. **AnalysisAgent** runs competitive benchmarking between the two vehicles
8. **ReportAgent** formats output in `Portfolio-Max` mode (user selected) with full comparison tables
9. **MonitoringAgent** records token usage for the entire pipeline
10. **UtilityAgent** sends progress events at each stage to the frontend

---

## Agents Replaced / Deprecated

| Old Agent(s) | Replaced By |
|---|---|
| `crawler_agent.py` | `discovery.py` |
| `oem_discovery_agent.py` | `discovery.py` |
| `research_agent.py` (v1 & v2) | `discovery.py` |
| `competitive_analysis.py` | `analysis.py` |
| `procurement_analysis.py` | `analysis.py` |
| `validation_agent.py` | `analysis.py` |
| `report_agent.py` | `report.py` |
| `formatter_agent.py` | `report.py` |
| `portfolio_agent.py` (v2) | `report.py` |
| `query_router.py` | `orchestrator.py` |
| `planner.py` | `orchestrator.py` |
| `validation.py` | `orchestrator.py` |
| `product_validation.py` | `orchestrator.py` |
| `conflict_resolution.py` | `orchestrator.py` |
| `query_planner.py` (v2) | `orchestrator.py` |
