# Profolio — System Architecture

**GT2 | Tata Motors Digital AI Labs**  
Enterprise GraphRAG Intelligence Platform — Neo4j-First, Retrieval-First, LLM-Last

---

## Part 1: Functional Architecture

The functional view describes **what the system does** — the user-facing flows, decision points, and high-level component responsibilities. It is intentionally free of implementation details.

```
╔══════════════════════════════════════════════════════════════════════════════════╗
║                       PROFOLIO — FUNCTIONAL ARCHITECTURE                        ║
╚══════════════════════════════════════════════════════════════════════════════════╝

  User
   │
   │  Natural language query
   │  (e.g. "Compare Tata Ace EV vs Mahindra Jeeto")
   ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  CHAT INTERFACE                                                                 │
│  ┌──────────────────────────────┐   ┌───────────────┐   ┌───────────────────┐  │
│  │  Chat Input + Send Button    │   │ Mode Toggle   │   │ Progress Tracker  │  │
│  │  (textarea + submit)         │   │ Flash / Max   │   │ (Live Agent Steps)│  │
│  └──────────────────────────────┘   └───────────────┘   └───────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────────────┘
                                 │ HTTP / WebSocket
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  INTELLIGENCE LAYER                                                             │
│                                                                                 │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │  ORCHESTRATOR  (The Brain)                                               │   │
│  │                                                                          │   │
│  │  1. Detect Intent   (comparison / lookup / procurement / portfolio)      │   │
│  │  2. Decompose Query (extract entities, product names, facets)            │   │
│  │  3. Enforce Token Budget   (check soft/hard limits)                      │   │
│  │  4. Route to Retrieval     (retrieve facts first, always)                │   │
│  │  5. Evaluate Confidence    (< 80% → trigger Research, ≥ 95% → skip)     │   │
│  │  6. Coordinate Agents      (analysis, report, progress updates)         │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│           │                        │                          │                 │
│           ▼                        ▼                          ▼                 │
│  ┌──────────────────┐  ┌────────────────────────┐  ┌──────────────────────┐    │
│  │  RETRIEVAL       │  │  DISCOVERY AGENT       │  │  ANALYSIS AGENT      │    │
│  │  ENGINE          │  │  (only if conf < 80%)  │  │  (complex intents)   │    │
│  │                  │  │                        │  │                      │    │
│  │  Cache → Graph   │  │  Freshness check       │  │  Benchmarking        │    │
│  │  → JSON → Web    │  │  Parallel web search   │  │  Procurement opt.    │    │
│  │                  │  │  (Tavily→Google→Bing)  │  │  Deep reasoning      │    │
│  │  Returns facts + │  │  Summarize → KG Sync   │  │                      │    │
│  │  confidence score│  │                        │  │                      │    │
│  └──────────────────┘  └────────────────────────┘  └──────────────────────┘    │
│           │                        │                          │                 │
│           └────────────────────────┴──────────────────────────┘                │
│                                    │                                            │
│                                    ▼                                            │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │  REPORT AGENT  (Final Formatter)                                         │   │
│  │                                                                          │   │
│  │  Portfolio-Flash  →  Concise, max 3 tables, < 500 tokens               │   │
│  │  Portfolio-Max    →  Detailed, max 10 tables, full citations            │   │
│  │  DOCX Export      →  Downloadable report artifact                       │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼  Formatted response (Markdown / JSON)
                           CHAT INTERFACE
                         (renders to user)


  BACKGROUND SERVICES (always running)
  ──────────────────────────────────────
  ┌──────────────────────┐  ┌───────────────────────┐  ┌───────────────────────┐
  │  KNOWLEDGE GRAPH     │  │  MONITORING AGENT     │  │  UTILITY AGENT        │
  │  AGENT               │  │                       │  │                       │
  │                      │  │  Token event logging  │  │  Health checks        │
  │  Weekly sync (cron)  │  │  Cost calculation     │  │  WebSocket progress   │
  │  Schema enforcement  │  │  Budget alerts        │  │  Error handling       │
  │  Incremental upserts │  │  Dashboard export     │  │  Cache management     │
  └──────────────────────┘  └───────────────────────┘  └───────────────────────┘
```

---

## Part 2: Technical Architecture

The technical view describes **how the system is built** — the concrete modules, data flows, storage layers, protocols, and technology choices.

```
╔══════════════════════════════════════════════════════════════════════════════════╗
║                        PROFOLIO — TECHNICAL ARCHITECTURE                        ║
╚══════════════════════════════════════════════════════════════════════════════════╝

┌──────────────────────────────── FRONTEND LAYER ─────────────────────────────────┐
│  React + TypeScript + Vite                                                       │
│                                                                                  │
│  ChatInput.tsx          ─── POST /api/chat          ──► FastAPI Router           │
│  PortfolioModeToggle.tsx ─── mode: Flash | Max      ──► Request body param       │
│  ProgressTracker.tsx    ─── WS  /ws/progress/{sid} ──► WebSocket endpoint        │
│  TokenDashboard.tsx     ─── GET /api/admin/metrics  ──► MonitoringAgent          │
└──────────────────────────────────────────────────────────────────────────────────┘
                                     │ HTTP / WS
                                     ▼
┌──────────────────────────────── API GATEWAY ────────────────────────────────────┐
│  FastAPI  +  Uvicorn                                                             │
│                                                                                  │
│  POST /api/chat                     ─── ChatRouter                              │
│  WS   /ws/progress/{session_id}     ─── ProgressWebSocket                      │
│  GET  /api/admin/metrics            ─── AdminRouter                             │
│  POST /api/admin/sync/run           ─── SyncRouter (manual trigger)             │
│                                                                                  │
│  Middleware: TokenTrackerMiddleware  ─── wraps all requests                     │
└──────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────── AGENT LAYER ────────────────────────────────────┐
│                                                                                  │
│  orchestrator.py ──────────────────────────────────────────────────────────┐    │
│  │  Intent detection (keyword + embedding classification)                  │    │
│  │  Query decomposition  →  entities[], intent_type, facets               │    │
│  │  Token budget check   ←  TokenBudgetManager                            │    │
│  │  Progress emit        →  UtilityAgent.format_progress_message()        │    │
│  │                                                                         │    │
│  ├── calls RetrievalEngine.retrieve(entities)                              │    │
│  │      confidence ≥ 95%  →  skip discovery, go to analysis               │    │
│  │      confidence  80-94% →  proceed with partial data                    │    │
│  │      confidence < 80%  →  trigger DiscoveryAgent.run(query)             │    │
│  │                                                                         │    │
│  ├── calls AnalysisAgent.run(query, context, intent)  [complex only]       │    │
│  └── calls ReportAgent.generate(analysis, mode=Flash|Max)                  │    │
│                                                                            │    │
│  discovery.py          analysis.py          report.py                     │    │
│  ─────────────         ───────────          ─────────                     │    │
│  ParallelSearch        Benchmarking         Flash formatter               │    │
│  FreshnessEngine       Procurement          Max formatter                 │    │
│  KnowledgeSync         Deep reasoning       DOCX export                  │    │
│  Summarization         Intent routing       Markdown sanitize             │    │
│                                                                            │    │
│  knowledge_graph.py    monitoring.py        utility.py                    │    │
│  ────────────────────  ─────────────────    ──────────                    │    │
│  Schema enforcement    Token events         Health checks                 │    │
│  Weekly sync trigger   Cost calculation     WS message format             │    │
│  Incremental upserts   Alert thresholds     Error wrapping                │    │
│  Rollback support      Dashboard JSON       Cache invalidation            │    │
└────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────── RETRIEVAL & CONTEXT LAYER ──────────────────────────────┐
│                                                                                  │
│  engine.py  (RetrievalEngine)                                                    │
│  ┌─────────────────────────────────────────────────────────────────────────┐    │
│  │  Step 1  In-memory cache    →  cache.get(query_hash)                    │    │
│  │  Step 2  Neo4j              →  cypher_templates.get_query(template)     │    │
│  │                             →  driver.session().run(cypher, **params)   │    │
│  │  Step 3  JSON store         →  json.load(knowledge/{entity}.json)       │    │
│  │  Step 4  Predefined Cypher  →  cypher_templates.CYPHER_TEMPLATES[name]  │    │
│  │  Step 5  LLM Cypher         →  llm_service.chat(cypher_prompt)          │    │
│  │  Step 6  Web search         →  search_service.execute(query)            │    │
│  │  Step 7  LLM reasoning      →  llm_service.chat(reasoning_prompt)       │    │
│  └─────────────────────────────────────────────────────────────────────────┘    │
│                                     │                                            │
│  context_builder.py  ←── raw facts ─┘                                           │
│  ┌────────────────────────────────────────────────────┐                         │
│  │  Deduplication  →  remove duplicate facts          │                         │
│  │  Source ranking →  official > dealer > portal      │                         │
│  │  Compression    →  trim to token budget            │                         │
│  │  Output         →  compressed_context dict         │                         │
│  └────────────────────────────────────────────────────┘                         │
└──────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌────────────────────────── LLM PROVIDER LAYER ───────────────────────────────────┐
│                                                                                  │
│  llm_service.py  (LLMProvider Protocol)                                          │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │  interface:  chat(messages) / embed(texts) / get_token_count(text)       │   │
│  │                                                                           │   │
│  │  GeminiProvider    ──►  Google Gemini 1.5 Pro / Flash                    │   │
│  │  GroqProvider      ──►  Llama-3 / Mixtral  (fast inference)              │   │
│  │  NvidiaProvider    ──►  Nemotron  (high reasoning)                       │   │
│  │  OllamaProvider    ──►  Local models  (offline / private)                │   │
│  │  OpenRouterProvider ─►  Multi-model aggregator                           │   │
│  │  HuggingFaceProvider ─► Custom fine-tuned models                         │   │
│  │                                                                           │   │
│  │  Routing:  soft token limit hit → route to cheaper provider              │   │
│  │  Fallback: provider 503 → retry next provider in priority list           │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌───────────────────────────── KNOWLEDGE LAYER ───────────────────────────────────┐
│                                                                                  │
│  knowledge/sync_service.py  (KnowledgeSyncService)                              │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │  ingest_knowledge(entity_type, data, source, confidence)                 │   │
│  │    → _apply_versioning()  [created_at, updated_at, version, confidence]  │   │
│  │    → _sync_neo4j()        [MERGE (n:Type {id}) SET n += props]           │   │
│  │    → _sync_json()         [update JSON backup file]                      │   │
│  │    → _sync_sqlite()       [update operational log]                       │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  knowledge/freshness_engine.py                                                   │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │  check(query)  →  hash query  →  lookup cache entry                      │   │
│  │  if entry.updated_at > (now - 30 days):  return cached_result            │   │
│  │  else:  return None  →  trigger fresh web search                         │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  knowledge/schema.py                                                             │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │  Node Labels (18): OEM, Product, Category, FuelType, Market, Region,     │   │
│  │    Dealer, Competitor, Specification, Application, CustomerSegment,       │   │
│  │    Document, Source, Technology, Regulation, Component, Supplier, Feature │   │
│  │  Relationships: MANUFACTURES, BELONGS_TO, USES_FUEL, COMPETES_WITH,      │   │
│  │    LOCATED_IN, HAS_SPEC, REFERENCES, TARGETS_MARKET                      │   │
│  │  enforce_schema(driver) → creates UNIQUE constraints + indexes           │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌────────────────────────────── STORAGE LAYER ────────────────────────────────────┐
│                                                                                  │
│  ┌──────────────────────────┐  ┌─────────────────────┐  ┌───────────────────┐  │
│  │  NEO4J                   │  │  JSON FILES          │  │  SQLITE           │  │
│  │  (Primary Source of      │  │  (Read Fallback)     │  │  (Operational     │  │
│  │   Truth)                 │  │                      │  │   Metadata)       │  │
│  │                          │  │  Profolio Vault/     │  │                   │  │
│  │  Versioned KG nodes      │  │  knowledge/*.json    │  │  Token events     │  │
│  │  Relationship graph      │  │                      │  │  Session logs     │  │
│  │  UNIQUE constraints      │  │  Updated after       │  │  Cache indices    │  │
│  │  Indexed for speed       │  │  every Neo4j write   │  │  LLM usage log    │  │
│  │                          │  │                      │  │                   │  │
│  │  Read when: always       │  │  Read when: Neo4j    │  │  Read when:       │  │
│  │  Write when: all syncs   │  │  unavailable         │  │  metrics queries  │  │
│  └──────────────────────────┘  └─────────────────────┘  └───────────────────┘  │
│                                                                                  │
│  ┌──────────────────────────┐                                                    │
│  │  IN-MEMORY CACHE         │                                                    │
│  │  (Highest Priority)      │                                                    │
│  │                          │                                                    │
│  │  Key: SHA256(query)      │                                                    │
│  │  TTL: 30 days            │                                                    │
│  │  Backed by FreshnessEng  │                                                    │
│  └──────────────────────────┘                                                    │
└──────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────── SCHEDULED TASK LAYER ───────────────────────────────────┐
│                                                                                  │
│  tasks/weekly_update.py                                                          │
│  APScheduler  ─── Cron: 0 2 * * 0  (Every Sunday 02:00 UTC)                    │
│                                                                                  │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │  weekly_update_job()                                                      │   │
│  │    → Fetch OEM source data  (API endpoints / configured registries)       │   │
│  │    → SyncOrchestrator.run_weekly_sync(source_data)                        │   │
│  │       for each item:                                                      │   │
│  │         → conflict detection  (newer timestamp wins)                      │   │
│  │         → duplicate detection (MERGE prevents duplication)                │   │
│  │         → KnowledgeSyncService.ingest_knowledge()                         │   │
│  │         → Neo4j MERGE commit → JSON sync                                  │   │
│  │    → Audit log: {success: N, error: M}                                    │   │
│  │    → MonitoringAgent alert if error_rate > 1%                             │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────── TOKEN TRACKING LAYER ───────────────────────────────────┐
│                                                                                  │
│  core/token_tracker.py   ←── called by every agent, before and after LLM call  │
│  core/token_budget.py    ←── enforces per-user / per-session limits             │
│  core/token_schema.py    ←── Pydantic models: TokenEvent, TokenUsage            │
│                                                                                  │
│  Flow:                                                                           │
│    Agent calls LLM  →  pre-check budget (warn at 80%, refuse at 100%)           │
│    LLM responds     →  track_event(agent, model, provider, in_tok, out_tok)     │
│    Event stored     →  in-memory list + JSONL audit file                        │
│    MonitoringAgent  →  reads events, calculates cost, exports dashboard JSON    │
│                                                                                  │
│  Budget tiers:  per-query / per-user / per-agent / daily / monthly              │
│  Auto-routing:  soft limit hit → switch to cheaper provider (Groq > Gemini)     │
└──────────────────────────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════════
                     COMPLETE REQUEST LIFECYCLE (TRACE)
═══════════════════════════════════════════════════════════════════════════════════

  User: "Compare Tata Ace EV vs Mahindra Jeeto"
    │
    ├─ POST /api/chat  {query, session_id, mode="Portfolio-Max"}
    │
    ├─ TokenTrackerMiddleware  ─── log request start
    │
    ├─ OrchestratorAgent
    │   ├─ Intent: "comparison"
    │   ├─ Entities: ["Tata Ace EV", "Mahindra Jeeto"]
    │   ├─ Budget check: OK
    │   └─ Emit WS: "Retrieving knowledge..."
    │
    ├─ RetrievalEngine
    │   ├─ Cache: miss
    │   ├─ Neo4j: Tata Ace EV found (conf=100%), Jeeto missing (conf=0%)
    │   └─ Average confidence: 50%  →  below 80% gate
    │
    ├─ DiscoveryAgent  (triggered)
    │   ├─ FreshnessEngine: Jeeto not cached
    │   ├─ ParallelSearch: Tavily + Google + Bing (asyncio.gather)
    │   ├─ Summarize results  (50% token reduction)
    │   └─ KnowledgeSyncService.ingest_knowledge(Jeeto, conf=85%)
    │         → Neo4j MERGE  →  JSON sync
    │
    ├─ ContextBuilder
    │   ├─ Merge Tata + Jeeto facts
    │   ├─ Deduplicate + rank by source credibility
    │   └─ Compress to token budget
    │
    ├─ AnalysisAgent  (comparison intent)
    │   └─ Competitive benchmarking: GVW, payload, range, price, segments
    │
    ├─ ReportAgent  (mode=Portfolio-Max)
    │   ├─ Format: max 10 tables, full citations
    │   ├─ Sanitize markdown
    │   └─ Return structured response
    │
    ├─ TokenTracker  ─── log all events (Gemini tokens, search API calls)
    └─ Response  ─── streamed to frontend via HTTP + WS progress updates
```

---

## Architecture Decision Records

All major architectural decisions are documented in [adr.md](adr.md). Key decisions:

| ADR | Decision | Status |
|-----|----------|--------|
| ADR-001 | Neo4j as primary source of truth | Accepted |
| ADR-002 | 7-level retrieval hierarchy | Accepted |
| ADR-003 | Provider abstraction (6 providers) | Accepted |
| ADR-004 | Agent consolidation after audit | Accepted |
| ADR-005 | Feature flags for risky rollouts | Accepted |
| ADR-006 | Token budget tiers (soft/hard) | Accepted |
| ADR-007 | Performance budgets (non-negotiable) | Accepted |
| ADR-008 | Definition of Done checklist | Accepted |
| ADR-009 | WebSocket progress tracking | Accepted |
| ADR-010 | Portfolio-Flash / Portfolio-Max toggle | Accepted |

---

## Post-Consolidation Status

| Metric | Before | After |
|--------|--------|-------|
| Agent files | 27+ | 8 |
| Token/query | ~3,000–5,000 | Target < 1,500 |
| Latency | Variable | Target < 10s p95 |
| Neo4j confidence | Experimental | Target 95%+ |
| Weekly KG updates | Manual | Automated (cron) |
| Provider lock-in | Hardcoded Gemini | 6-provider abstraction |
| Test coverage | Partial | 90%+ critical modules |
