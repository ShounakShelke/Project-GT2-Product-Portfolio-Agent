# Profolio Project GT2 — Complete Project Summary

> **Developed by Tata Motors Digital AI Labs**  
> Enterprise GraphRAG Intelligence Platform for Commercial Vehicle Product Knowledge, Competitive Analysis, and Procurement Advisory

---

## Project Overview

**Profolio** is an enterprise-grade AI intelligence platform that answers complex commercial vehicle queries with near-zero hallucination. Instead of asking an LLM to "think" about product specifications, it retrieves verified facts from a structured Neo4j Knowledge Graph and only invokes the LLM as a final formatter and reasoner.

### Core Architecture Principles

| Principle | Implementation |
|-----------|---------------|
| **Retrieval-First, LLM-Last** | 7-level retrieval hierarchy before any LLM call |
| **Neo4j-First** | Graph DB as primary source of truth; JSON as read fallback |
| **Token-Efficient** | Context Builder compresses facts before LLM ingestion |
| **Confidence-Gated** | 80%/95% confidence gates control Discovery Agent activation |
| **Provider-Agnostic** | Unified LLM abstraction: Gemini, Groq, NVIDIA, Ollama, OpenRouter, HuggingFace |
| **Zero-Hallucination Policy** | All facts sourced from verified, versioned graph nodes |
| **Automated Knowledge Refresh** | Weekly cron sync from OEM sources into Neo4j |

---

## The 8 Consolidated Agent Architecture

Migrated from **27+ fragmented agents** to **8 consolidated agents**:

| # | Agent | File | Role | Replaces |
|---|-------|------|------|----------|
| 1 | **OrchestratorAgent** | `orchestrator.py` | Brain / Router | `query_router`, `planner`, `validation`, `product_validation`, `conflict_resolution`, `query_planner` |
| 2 | **DiscoveryAgent** | `discovery.py` | Researcher / Crawler | `crawler_agent`, `oem_discovery_agent`, `research_agent` (v1+v2) |
| 3 | **AnalysisAgent** | `analysis.py` | Thinker / Reasoner | `competitive_analysis`, `procurement_analysis`, `validation_agent` |
| 4 | **ReportAgent** | `report.py` | Formatter / Exporter | `report_agent`, `report`, `formatter_agent`, `portfolio_agent` |
| 5 | **KnowledgeGraphAgent** | `knowledge_graph.py` | Graph Manager | `kg_manager` (extracted) |
| 6 | **MonitoringAgent** | `monitoring.py` | Observer / Accountant | New |
| 7 | **UtilityAgent** | `utility.py` | Helper / Health | New |
| 8 | **TokenTracker** | `core/token_tracker.py` | Cost Tracker (embedded) | SQLite-only tracker (upgraded) |

### Full Pipeline Flow

```
User Query
    │
    ▼
┌─────────────────┐     Low Confidence (<80%)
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

## Project Directory Structure

```
Project GT2/
├── .git/                              # Git repository
├── .gitignore                         # Git ignore rules
├── AGENTS.md                          # 8-agent architecture documentation
├── adr.md                             # 10 Architecture Decision Records
├── architecture.md                    # System architecture (functional + technical)
├── CHANGELOG.md                       # Full change history
├── config.py                          # Application configuration
├── config/                            # Configuration files
│   ├── .env.backup                    # Environment backup
│   ├── config.py                      # Config loader
│   └── response_modes.json            # Response mode definitions
├── data/                              # Data files
│   ├── company_products.db            # SQLite database
│   ├── Company_Product_Details_KG.json # Knowledge Graph JSON export
│   ├── draf_local.db                  # Local draft database
│   ├── neo4j_queries.cypher           # Cypher query templates
│   └── schema.sql                     # SQL schema definitions
├── deploy/                            # Deployment configs
│   └── docker-compose.yml             # Docker Compose for services
├── docs/                              # Documentation
│   ├── agent.md                       # Agent documentation
│   ├── AgenticWorkflow.md             # Workflow documentation
│   ├── AGENT_SPECIFICATIONS.md        # Agent specifications
│   ├── ANSWER_GENERATION.md           # Answer generation docs
│   ├── ANSWER_MODES.md                # Response modes
│   ├── API_Documentation.md           # API docs
│   ├── API_REFERENCE.md               # API reference
│   ├── ARCHITECTURE.md                # Architecture overview
│   ├── ARCHITECTURE_DIAGRAMS.md       # Architecture diagrams
│   ├── DATABASE_SCHEMA.md             # Database schema
│   ├── DEPLOYMENT.md                  # Deployment guide
│   ├── DEPLOYMENT_ALTERNATIVES.md     # Alternative deployments
│   ├── ENVIRONMENT.md                 # Environment setup
│   ├── FOLDER_STRUCTURE.md            # Folder structure docs
│   ├── frontend-integration-report.md # Frontend integration
│   ├── GraphRAG.md                    # GraphRAG explanation
│   ├── HANDOVER_GUIDE.md              # Handover guide
│   ├── htmlcg.md                      # HTML code generation
│   ├── INDEX.md                       # Documentation index
│   ├── INFORMATICS.md                 # Informatics docs
│   ├── KG.md                          # Knowledge Graph docs
│   ├── model_comparison.md            # Model comparison
│   ├── MODEL_MODES.md                 # Model modes
│   ├── Neo4j_Guide.md                 # Neo4j guide
│   ├── OBSIDIAN_GUIDE.md              # Obsidian guide
│   ├── PORTFOLIO_AGENT.md             # Portfolio agent docs
│   ├── PROJECT_AUDIT.md               # Project audit
│   ├── PROJECT_DOCUMENTATION.md       # Project documentation
│   ├── README.md                      # Documentation README
│   ├── REFACTOR_SUMMARY.md            # Refactoring summary
│   ├── REPOSITORY_STRUCTURE.md        # Repository structure
│   ├── RETRIEVAL_FLOW.md              # Retrieval flow docs
│   ├── RUN_DEMO_SCRIPT.md             # Demo script
│   ├── SECURITY.md                    # Security documentation
│   ├── TEST_REPORT.md                 # Test report
│   ├── token.md                       # Token tracking docs
│   └── Testing.md                     # Testing documentation
├── LICENSE                            # MIT License
├── migration_plan.md                  # Migration plan
├── implementation_plan.md             # 6-phase implementation plan
├── testing_plan.md                    # Testing strategy
├── run.ps1                            # Windows run script
├── run.sh                             # Unix run script
├── fix_imports.py                     # Import fixing script
├── search_dashboard.py                # Search dashboard
├── search_logo.py                     # Logo search
├── temp.md                            # Temporary notes
├── updates29.md                       # July 29 updates
│
├── Agents/                            # Legacy agents directory
├── app/                               # Legacy app directory
│   └── storage/                       # Storage directories
│       ├── extracted/
│       ├── ingested/
│       ├── logs/
│       └── raw/
├── apps/                              # Main applications (monorepo)
│   ├── backend/                       # FastAPI Backend
│   │   ├── .venv/                     # Python virtual environment
│   │   ├── alembic/                   # Database migrations
│   │   │   └── versions/
│   │   ├── app/                       # Main application package
│   │   │   ├── agents/                # 8 Consolidated Agents
│   │   │   │   ├── analysis.py        # Analysis Agent (competitive benchmarking, procurement, deep reasoning)
│   │   │   │   ├── discovery.py       # Discovery Agent (parallel web search, freshness check, summarization)
│   │   │   │   ├── image_agents.py    # Image processing agents
│   │   │   │   ├── knowledge_graph.py # Knowledge Graph Agent (schema, weekly sync, upserts)
│   │   │   │   ├── monitoring.py      # Monitoring Agent (token events, cost, alerts, dashboard)
│   │   │   │   ├── orchestrator.py    # Orchestrator Agent (intent detection, routing, confidence gates)
│   │   │   │   ├── report.py          # Report Agent (Flash/Max formatting, DOCX export)
│   │   │   │   ├── utility.py         # Utility Agent (health checks, WS progress, error handling)
│   │   │   │   └── __init__.py
│   │   │   ├── api/                   # FastAPI routes
│   │   │   ├── config/                # Configuration management
│   │   │   ├── core/                  # Core services
│   │   │   │   ├── token_tracker.py   # Token tracking service
│   │   │   │   ├── token_budget.py    # Budget enforcement (soft/hard limits)
│   │   │   │   └── token_schema.py    # Pydantic models (TokenEvent, TokenUsage)
│   │   │   ├── data/                  # Data access layer
│   │   │   ├── extractors/            # Data extraction utilities
│   │   │   ├── ingestion/             # Data ingestion pipelines
│   │   │   ├── knowledge/             # Knowledge layer
│   │   │   │   ├── schema.py          # Neo4j schema (18 node labels, 8 relationships)
│   │   │   │   ├── sync_service.py    # Knowledge sync (Neo4j/JSON/SQLite)
│   │   │   │   └── freshness_engine.py # 30-day freshness check, no duplicate research
│   │   │   ├── models/                # Data models
│   │   │   ├── pipelines/             # Processing pipelines
│   │   │   ├── prompt_manager/        # Prompt templates
│   │   │   ├── rag/                   # RAG components
│   │   │   ├── repositories/          # Data repositories
│   │   │   ├── retrieval/             # Retrieval Engine
│   │   │   │   ├── engine.py          # 7-level retrieval hierarchy
│   │   │   │   ├── context_builder.py # Context compression & deduplication
│   │   │   │   └── cypher_templates.py # 12 predefined Cypher templates
│   │   │   ├── schemas/               # Pydantic schemas
│   │   │   ├── services/              # External services
│   │   │   │   ├── agents/            # Agent services
│   │   │   │   ├── graph/             # Graph services
│   │   │   │   ├── recovery/          # Recovery services
│   │   │   │   └── validation/        # Validation services
│   │   │   ├── storage/               # Storage directories
│   │   │   │   ├── extracted/
│   │   │   │   ├── high_accuracy_rag/
│   │   │   │   ├── images/
│   │   │   │   ├── ingested/
│   │   │   │   ├── logs/
│   │   │   │   ├── oem_rag/
│   │   │   │   ├── raw/
│   │   │   │   ├── reports/
│   │   │   │   └── temp/
│   │   │   ├── tasks/                 # Scheduled tasks
│   │   │   │   └── weekly_update.py   # APScheduler weekly sync (Sunday 02:00 UTC)
│   │   │   ├── templates/             # Template files
│   │   │   ├── utils/                 # Utility functions
│   │   │   └── vector/                # Vector operations
│   │   ├── backend/                   # Backend logs
│   │   ├── data/                      # Backend data
│   │   │   ├── sources/
│   │   │   └── taxonomy/
│   │   ├── scripts/                   # Utility scripts
│   │   └── tests/                     # Backend tests
│   └── frontend/                      # React + TypeScript + Vite Frontend
│       ├── node_modules/              # NPM dependencies
│       ├── src/
│       │   ├── assets/                # Static assets
│       │   ├── components/
│       │   │   ├── cards/             # Card components
│       │   │   ├── chat/              # Chat components
│       │   │   │   ├── ChatInput.tsx          # Chat input with send button
│       │   │   │   ├── ChatWindow.tsx         # Main chat window
│       │   │   │   ├── ConversationView.tsx   # Conversation display
│       │   │   │   ├── Hero.tsx               # Hero section
│       │   │   │   ├── ModelSelector.tsx      # LLM model selector
│       │   │   │   ├── PortfolioModeToggle.tsx # Flash/Max toggle (chatbar)
│       │   │   │   ├── ProgressTracker.tsx    # WebSocket progress tracker
│       │   │   │   └── TokenDashboard.tsx     # Admin token monitoring
│       │   │   └── ui/                # UI components (shadcn/ui)
│       │   ├── data/                  # Client-side data
│       │   ├── hooks/                 # React hooks
│       │   ├── lib/                   # Utility libraries
│       │   ├── routes/                # React Router routes
│       │   ├── router.tsx             # Router configuration
│       │   ├── routeTree.gen.ts       # Generated route tree
│       │   ├── server.ts              # SSR server
│       │   ├── start.ts               # App entry point
│       │   ├── styles.css             # Global styles
│       │   └── vite-env.d.ts          # Vite types
│       ├── package.json               # NPM package config
│       ├── tsconfig.json              # TypeScript config
│       └── vite.config.ts             # Vite config
├── archive/                           # Archived legacy code
│   ├── Agent Chatbot/                 # Old chatbot module
│   ├── Chatbot_v2/                    # Chatbot v2
│   ├── Knowledge Graph/               # Old KG code
│   ├── neo4j/                         # Old Neo4j code
│   └── node_modules/                  # Old node modules
├── Backend/                           # Legacy backend
├── Core/                              # Legacy core
│   └── engine/                        # Legacy engine
├── Frontend/                          # Legacy frontend
├── Graph/                             # Legacy graph
├── LLM/                               # Legacy LLM
├── Models/                            # Legacy models
├── Output/                            # Legacy output
├── Retrievers/                        # Legacy retrievers
├── Services/                          # Legacy services
├── Utilities/                         # Legacy utilities
├── knowledge/                         # Obsidian knowledge base
│   ├── .obsidian/                     # Obsidian config
│   ├── AI/                            # AI research notes
│   ├── Architecture/                  # Architecture docs
│   ├── Assets/                        # Asset references
│   ├── Backend/                       # Backend notes
│   ├── Daily/                         # Daily notes
│   ├── Database/                      # Database notes
│   ├── Decisions/                     # Decision records
│   ├── Deployment/                    # Deployment notes
│   ├── Development/                   # Development notes
│   ├── Features/                      # Feature specs
│   ├── Frontend/                      # Frontend notes
│   ├── MeetingNotes/                  # Meeting notes
│   ├── References/                    # Reference materials
│   ├── Research/                      # Research notes
│   ├── INDEX.md                       # Knowledge index
│   └── README.md                      # Knowledge base README
├── Prompts/                           # Prompt templates
│   └── templates/
├── Reports/                           # Generated reports
│   └── response_validation_report.md
├── scripts/                           # Utility scripts
│   └── build_obsidian_index.py        # Obsidian index builder
├── tests/                             # Test files
│   └── test_response_modes.py         # Response mode tests
├── terminal/                          # Terminal chatbot modules
│   ├── chatbot_module/                # Terminal chatbot
│   ├── chatbot_module_v1.5/           # v1.5
│   ├── chatbot_module_v2/             # v2
│   ├── data/                          # Terminal data
│   ├── docs/                          # Terminal docs
│   ├── logs/                          # Terminal logs
│   └── reports/                       # Terminal reports
└── Profolio Vault/                    # Profolio vault (duplicate structure)
    ├── .obsidian/
    ├── apps/
    ├── archive/
    ├── config/
    ├── docs/
    ├── knowledge/
    └── scripts/
```

---

## Key Technical Components

### 1. Retrieval Engine (7-Level Hierarchy)

```python
# Priority order (strict):
1. In-memory cache          → < 1ms
2. Neo4j Knowledge Graph    → < 300ms p95
3. JSON secondary store     → < 50ms
4. Predefined Cypher templates
5. Validated LLM-generated Cypher
6. Parallel Web Search      → Tavily → Google → Bing
7. LLM reasoning            → Last resort only
```

**Files:**
- `apps/backend/app/retrieval/engine.py` — Main retrieval logic
- `apps/backend/app/retrieval/context_builder.py` — Compression & deduplication
- `apps/backend/app/retrieval/cypher_templates.py` — 12 predefined Cypher templates

### 2. Neo4j Knowledge Graph Schema

**18 Node Labels:** `OEM`, `Product`, `Category`, `FuelType`, `Market`, `Region`, `Dealer`, `Competitor`, `Specification`, `Application`, `CustomerSegment`, `Document`, `Source`, `Technology`, `Regulation`, `Component`, `Supplier`, `Feature`

**8 Relationships:** `MANUFACTURES`, `BELONGS_TO`, `USES_FUEL`, `COMPETES_WITH`, `LOCATED_IN`, `HAS_SPEC`, `REFERENCES`, `TARGETS_MARKET`

**Files:**
- `apps/backend/app/knowledge/schema.py` — Schema definitions & enforcement
- `apps/backend/app/knowledge/sync_service.py` — Triple-sync (Neo4j + JSON + SQLite)
- `apps/backend/app/knowledge/freshness_engine.py` — 30-day freshness policy

### 3. Token Tracking System

**Files:**
- `apps/backend/app/core/token_schema.py` — Pydantic models (`TokenEvent`, `TokenUsage`)
- `apps/backend/app/core/token_tracker.py` — Event logging & budget checks
- `apps/backend/app/core/token_budget.py` — Budget enforcement (80% warning, 100% refusal)

**Features:**
- Per-model, per-agent, per-user, per-session tracking
- Daily/weekly/monthly aggregation
- Auto-routing to cheaper models on soft limit
- JSONL audit export

### 4. Weekly Update Pipeline

**Files:**
- `apps/backend/app/tasks/weekly_update.py` — APScheduler cron job
- `apps/backend/app/services/sync_service.py` — Sync orchestration

**Schedule:** Every Sunday 02:00 UTC  
**Process:** Fetch OEM data → Conflict detection → Incremental upserts → Neo4j MERGE → JSON sync → Audit log

### 5. Frontend Components

| Component | File | Purpose |
|-----------|------|---------|
| `PortfolioModeToggle` | `components/chat/PortfolioModeToggle.tsx` | Flash/Max toggle in chatbar |
| `ProgressTracker` | `components/chat/ProgressTracker.tsx` | WebSocket live agent progress |
| `TokenDashboard` | `components/chat/TokenDashboard.tsx` | Admin monitoring dashboard |
| `ChatInput` | `components/chat/ChatInput.tsx` | Query input with model selector |
| `ChatWindow` | `components/chat/ChatWindow.tsx` | Main chat interface |
| `ConversationView` | `components/chat/ConversationView.tsx` | Message rendering |

---

## Response Modes

| Mode | Tables | Token Output | Use Case |
|------|--------|-------------|----------|
| **Portfolio-Flash** | Max 3 | < 500 tokens | Quick lookups, spec checks |
| **Portfolio-Max** | Max 10 | Unlimited | Deep competitive analysis, procurement reports |

Toggle location: **Chatbar** (not card expansion). Defaults to Flash.

---

## Performance Targets

| Metric | Target |
|--------|--------|
| Cypher query latency | < 300ms p95 |
| End-to-end response | < 10s p95 |
| Token reduction vs baseline | ≥ 50% |
| Cache hit rate | > 70% weekly avg |
| LLM fallback rate | < 10% of queries |
| Weekly update success | > 99% |
| Neo4j confidence gate | 95%+ for production data |

---

## Tech Stack

### Backend
- **Runtime:** Python 3.11+, FastAPI, Uvicorn
- **Knowledge Graph:** Neo4j (Aura / Enterprise)
- **Search:** Tavily API, Google Custom Search, Bing Search API
- **LLM Providers:** Google Gemini, Groq (Llama/Mixtral), NVIDIA Nemotron, Ollama, OpenRouter, HuggingFace
- **Scheduler:** APScheduler (weekly OEM data sync)
- **Storage:** Neo4j (primary), JSON files (fallback), SQLite (operational metadata)
- **Token Tracking:** In-memory + JSONL audit log

### Frontend
- **Framework:** React + TypeScript + Vite
- **Real-time:** WebSocket for agent progress tracking
- **UI Components:** Portfolio mode toggle, progress tracker, token dashboard

---

## Key Documentation Files

| Document | Description |
|----------|-------------|
| `README.md` | Project overview, quick start, architecture summary |
| `AGENTS.md` | Complete 8-agent specification with pipeline |
| `architecture.md` | Functional + technical architecture with Mermaid diagrams |
| `adr.md` | 10 Architecture Decision Records (ADR-001 to ADR-010) |
| `implementation_plan.md` | 6-phase build plan with file-level tasks |
| `migration_plan.md` | Zero-downtime Neo4j migration strategy |
| `testing_plan.md` | Unit, integration, chaos, and performance tests |
| `CHANGELOG.md` | Full change history with rationale |
| `docs/token.md` | Token tracking, budgets, and dashboard docs |

---

## Example Query Flow

**Query:** *"Compare Tata Ace EV vs Mahindra Jeeto"*

1. **Orchestrator** decomposes → `["Tata Ace EV", "Mahindra Jeeto", "Compare"]`
2. **RetrievalEngine** hits Neo4j → Ace EV found (100%), Jeeto missing (0%) → average **50%**
3. **Orchestrator** triggers **DiscoveryAgent** (confidence < 80%)
4. **DiscoveryAgent** runs parallel search → finds Jeeto specs from OEM site → summarises
5. **KnowledgeSyncService** upserts Jeeto into Neo4j and JSON
6. **KnowledgeGraphAgent** confirms schema constraints
7. **AnalysisAgent** runs competitive benchmarking (GVW, payload, range, price)
8. **ReportAgent** formats output in `Portfolio-Max` mode with full comparison tables
9. **MonitoringAgent** records token usage for entire pipeline
10. **UtilityAgent** sends progress events at each stage to frontend

---

## Migration Status

| Metric | Before | After |
|--------|--------|-------|
| Agent files | 27+ | 8 |
| Token/query | ~3,000–5,000 | Target < 1,500 |
| Latency | Variable | Target < 10s |
| Neo4j confidence | Experimental | Target 95%+ |
| Weekly updates | Manual | Automated (cron) |
| Provider lock-in | Hardcoded Gemini | 6-provider abstraction |
| Test coverage | Partial | 90%+ critical modules |

---

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- Neo4j 5.x (Aura Free or local)
- API keys: Gemini, Groq, Tavily (minimum)

### Backend
```bash
cd apps/backend
pip install -r requirements.txt
cp .env.example .env  # Fill in Neo4j URI, API keys
uvicorn app.main:app --reload
```

### Frontend
```bash
cd apps/frontend
npm install
npm run dev
```

### One-Time Knowledge Graph Migration
```bash
# After Neo4j is running and schema is initialized:
python apps/backend/scripts/migrate_json_to_neo4j.py
```

### Weekly Sync (Auto)
The scheduler starts automatically with the backend. Runs every Sunday at 02:00 UTC.  
Manual trigger: `POST /api/admin/sync/run`

---

## License

MIT — See [LICENSE](LICENSE)