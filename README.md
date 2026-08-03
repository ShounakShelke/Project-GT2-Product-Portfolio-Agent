# Project GT2 — Profolio: Enterprise GraphRAG Platform

> **Developed by Tata Motors Digital AI Labs**  
> An enterprise-grade AI intelligence platform for commercial vehicle product knowledge, competitive analysis, and procurement advisory — built on a Neo4j-first, Retrieval-First, LLM-Last architecture.

---

## What Is Profolio?

Profolio answers complex commercial vehicle queries with near-zero hallucination. Instead of asking an LLM to "think" about product specifications, it retrieves verified facts from a structured Knowledge Graph and only invokes the LLM as a final formatter and reasoner.

**Example queries it handles:**
- *"Compare all Tata EV trucks under ₹20 lakh against Mahindra equivalents"*
- *"What is the GVW and payload capacity of the Tata Ace EV?"*
- *"Which electric commercial vehicles compete with Ashok Leyland in the 3.5T segment?"*
- *"Recommend the best fleet mix for a 50-vehicle last-mile delivery operation in Maharashtra"*

---

## Core Architecture Principles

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

## The 8-Agent Architecture

| # | Agent | Role | Replaces |
|---|-------|------|----------|
| 1 | **OrchestratorAgent** | Brain / Router | `query_router`, `planner`, `validation`, `product_validation`, `conflict_resolution` |
| 2 | **DiscoveryAgent** | Researcher / Crawler | `crawler_agent`, `oem_discovery_agent`, `research_agent` (v1+v2) |
| 3 | **AnalysisAgent** | Thinker / Reasoner | `competitive_analysis`, `procurement_analysis`, `validation_agent` |
| 4 | **ReportAgent** | Formatter / Exporter | `report_agent`, `report`, `formatter_agent`, `portfolio_agent` |
| 5 | **KnowledgeGraphAgent** | Graph Manager | `kg_manager` (extracted) |
| 6 | **MonitoringAgent** | Observer / Accountant | New |
| 7 | **UtilityAgent** | Helper / Health | New |
| 8 | **TokenTracker** *(embedded)* | Cost Tracker | SQLite-only tracker (upgraded) |

> Previous architecture: **27+ fragmented micro-agents** → Now: **8 consolidated agents**

---

## Response Modes

| Mode | Tables | Token Output | Use Case |
|------|--------|-------------|----------|
| **Portfolio-Flash** | Max 3 | < 500 tokens | Quick lookups, spec checks |
| **Portfolio-Max** | Max 10 | Unlimited | Deep competitive analysis, procurement reports |

Toggle is located in the **Chatbar** (not card expansion). Defaults to Flash.

---

## Retrieval Hierarchy (Strict Order)

```
Priority 1  →  In-memory cache          (< 1ms)
Priority 2  →  Neo4j Knowledge Graph    (< 300ms p95)
Priority 3  →  JSON secondary store     (< 50ms)
Priority 4  →  Predefined Cypher templates
Priority 5  →  Validated LLM-generated Cypher
Priority 6  →  Parallel Web Search (Tavily → Google → Bing)
Priority 7  →  LLM reasoning            (last resort only)
```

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

## Project Structure

```
apps/
├── backend/
│   └── app/
│       ├── agents/              # 8 consolidated agents
│       │   ├── orchestrator.py
│       │   ├── discovery.py
│       │   ├── analysis.py
│       │   ├── report.py
│       │   ├── knowledge_graph.py
│       │   ├── monitoring.py
│       │   └── utility.py
│       ├── core/                # Token tracking, database, config
│       │   ├── token_tracker.py
│       │   ├── token_budget.py
│       │   └── token_schema.py
│       ├── retrieval/           # RetrievalEngine, Cypher templates
│       │   ├── engine.py
│       │   ├── context_builder.py
│       │   └── cypher_templates.py
│       ├── knowledge/           # Schema, sync, freshness
│       │   ├── schema.py
│       │   ├── sync_service.py
│       │   └── freshness_engine.py
│       ├── services/            # Search, LLM provider abstraction
│       │   ├── search_service.py
│       │   └── sync_service.py
│       └── tasks/               # Scheduled jobs
│           └── weekly_update.py
├── frontend/
│   └── src/
│       └── components/chat/
│           ├── PortfolioModeToggle.tsx
│           ├── ProgressTracker.tsx
│           └── TokenDashboard.tsx
├── scripts/
│   └── migrate_json_to_neo4j.py
docs/
├── token.md
├── agents.md
├── architecture.md
├── adr.md
├── implementation_plan.md
├── migration_plan.md
└── testing_plan.md
```

---

## Key Documentation

| Document | Description |
|----------|-------------|
| [agents.md](agents.md) | All 8 agents: role, merged sources, full pipeline |
| [architecture.md](architecture.md) | System architecture — functional & technical diagrams |
| [adr.md](adr.md) | 10 Architecture Decision Records with rationale |
| [implementation_plan.md](implementation_plan.md) | 6-phase build plan with file-level tasks |
| [migration_plan.md](migration_plan.md) | Zero-downtime Neo4j migration strategy |
| [testing_plan.md](testing_plan.md) | Unit, integration, chaos, and performance tests |
| [CHANGELOG.md](CHANGELOG.md) | Full change history with rationale |
| [docs/token.md](docs/token.md) | Token tracking, budgets, and dashboard |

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
The scheduler starts automatically with the backend. It runs every Sunday at 02:00 UTC.  
To trigger manually: `POST /api/admin/sync/run`

---

## License
MIT — See [LICENSE](LICENSE)
