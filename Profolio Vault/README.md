# README.md

**Path:** `README.md`

# Project Profolio — Enterprise Product Portfolio Intelligence Platform

> **Tata Motors Digital AI Labs** · GT2 · Minimal Agentic Architecture · Phase 2 v0.3.0

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://react.dev)
[![Neo4j](https://img.shields.io/badge/Neo4j-5.x-008CC1?logo=neo4j)](https://neo4j.com)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 🚀 Overview

**Profolio** is an enterprise-grade, AI-powered **Product Portfolio Intelligence Platform** for the commercial vehicle industry. The system follows a strict **Retrieval-First, LLM-Last** philosophy powered by a Neo4j Knowledge Graph and a minimal **8-agent orchestration architecture**.

Built for **Tata Motors Digital AI Labs**, Profolio covers India's entire commercial vehicle ecosystem — Tata Motors CV, Ashok Leyland, BharatBenz, Eicher, Mahindra, Volvo, Scania, MAN, Force Motors, Piaggio, and more.

> **Phase 2 Migration**: The legacy 27+ agent, 16-stage pipeline has been successfully consolidated into 8 specialized agents with strict confidence-gated routing through Neo4j first.

---

## ✨ Features

- 🧠 **8-Agent Minimal Architecture** — OrchestratorAgent → DiscoveryAgent → AnalysisAgent → ReportAgent + 4 infrastructure agents
- 🕸️ **Neo4j-First GraphRAG** — Deterministic graph retrieval before any LLM call
- 🔒 **Confidence Gates** — ≥95% → skip web search entirely; <80% → trigger DiscoveryAgent
- 📊 **Portfolio Generator** — DOCX portfolio reports with full specs for any OEM
- 🤖 **Multi-LLM Routing** — Gemini 2.0 Flash (primary) + Groq LLaMA (fallback)
- 🌐 **Parallel Search** — Tavily → Google CSE → Bing with asyncio.gather concurrency
- 🔄 **30-Day Freshness Engine** — No duplicate research, cached results returned instantly
- ⚡ **Streaming Responses** — Real-time NDJSON streaming with step-by-step WebSocket progress
- 💰 **Token Budget Manager** — Hard budget enforcement; auto-routes to cheaper model at 80% threshold

---

## 🏗 Architecture

```mermaid
graph TB
    UI[React Frontend<br/>Unified Chat Interface] -->|NDJSON Stream| API[FastAPI<br/>OrchestratorAgent]
    API --> NEO[(Neo4j<br/>Knowledge Graph)]
    NEO -->|≥95% Confidence| RPT[ReportAgent<br/>Flash / Max]
    NEO -->|<80% Confidence| DISC[DiscoveryAgent<br/>Parallel Web Search]
    DISC --> KGS[KnowledgeGraphAgent<br/>Upsert + JSON Sync]
    KGS --> ANL[AnalysisAgent<br/>Benchmarking / Procurement]
    ANL --> RPT
    RPT --> UI

    subgraph Infrastructure
        MON[MonitoringAgent<br/>Token Tracking & Costs]
        UTL[UtilityAgent<br/>Health, WebSocket, Errors]
        TKT[TokenTracker<br/>Budget Enforcement]
    end

    API -.-> MON
    API -.-> UTL
    API -.-> TKT
```

### The 8 Consolidated Agents

| # | Agent | Role | Merged From |
|---|-------|------|-------------|
| 1 | **OrchestratorAgent** | The Brain / Router | `query_router`, `planner`, `validation`, `product_validation`, `conflict_resolution`, `research_agent` |
| 2 | **DiscoveryAgent** | The Researcher | `crawler_agent`, `oem_discovery_agent`, `research_agent` (v1 & v2) |
| 3 | **AnalysisAgent** | The Thinker | `competitive_analysis`, `procurement_analysis`, `validation_agent` |
| 4 | **ReportAgent** | The Formatter | `report_agent`, `formatter_agent`, `portfolio_agent` (v2) |
| 5 | **KnowledgeGraphAgent** | The Graph Manager | Parts of `kg_manager` |
| 6 | **MonitoringAgent** | The Observer | New |
| 7 | **UtilityAgent** | The Helper | New |
| 8 | **TokenTracker** | The Accountant | Upgraded from SQLite-only |

---

## ⚡ Quick Start

```bash
# 1. Clone the project
# 2. Configure environment
cp apps/backend/.env.example apps/backend/.env
# Edit .env and add your API keys

# 3. Run everything (Windows)
.\run.ps1
```

**Default URLs:**
- Backend API: `http://127.0.0.1:8000`
- Frontend UI: `http://127.0.0.1:5173`
- API Docs: `http://127.0.0.1:8000/docs`

---

## 🛠 Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- Neo4j Desktop (optional — system degrades gracefully without it)

### Backend
```bash
cd apps/backend
python -m uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd apps/frontend
npm install
npm run dev
```

---

## 📁 Folder Structure

```
Project GT2/
├── apps/
│   ├── backend/
│   │   └── app/
│   │       ├── agents/           # 8 consolidated agents
│   │       │   ├── orchestrator.py   # The Brain (was: research_agent + 5 others)
│   │       │   ├── discovery.py      # The Researcher (was: crawler + oem_discovery + more)
│   │       │   ├── analysis.py       # The Thinker (was: competitive + procurement + more)
│   │       │   ├── report.py         # The Formatter (was: report_agent + portfolio + more)
│   │       │   ├── knowledge_graph.py  # The Graph Manager
│   │       │   ├── monitoring.py     # The Observer
│   │       │   └── utility.py        # The Helper
│   │       ├── api/routes.py     # FastAPI endpoints → OrchestratorAgent
│   │       ├── core/             # Config, DB, Token Tracker
│   │       ├── services/         # Retrieval Engine, Search, Catalog
│   │       └── schemas/          # Pydantic models (AgentReport, etc.)
│   └── frontend/
│       └── src/
│           ├── routes/index.tsx      # Unified chat interface (no model toggles)
│           ├── components/chat/      # Hero, ChatInput (simplified)
│           └── lib/workspace-context.tsx  # Streamlined state (no V1/V2 state)
├── Profolio Vault/           # This Obsidian knowledge vault
├── docs/                     # Technical documentation
│   ├── htmlcg.md             # Presentation content & review notes
│   └── deep_research_comparison.html
├── archive/                  # Deprecated Chatbot_v2 and legacy agents
├── architecture.md           # Full system architecture reference
└── agents.md                 # Agent specifications (AGENTS.md rules)
```

---

## 🔧 Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend Framework | FastAPI 0.111 + Uvicorn |
| Language (Backend) | Python 3.11+ |
| Knowledge Graph | Neo4j 5.x |
| Graph Querying | Cypher (MERGE-based upserts) |
| LLM Primary | Google Gemini 2.0 Flash |
| LLM Fallback | Groq LLaMA 3.3-70b |
| Search | Tavily → Google CSE → Bing (parallel) |
| Freshness Cache | 30-day rule (no duplicate crawls) |
| Frontend Framework | React 18 + Vite + TanStack Start |
| Language (Frontend) | TypeScript |
| Routing | TanStack Router v1 |
| Styling | TailwindCSS v4 |
| Animations | Framer Motion |
| UI Components | shadcn/ui + Radix UI |
| DOCX Generation | python-docx |

---

## 📚 Key Documentation

| Document | Description |
|----------|-------------|
| [[knowledge/Architecture/SystemArchitecture\|System Architecture]] | Full 8-agent system diagram |
| [[knowledge/Backend/OrchestratorAgent\|Orchestrator Agent]] | Intent detection, confidence gates, routing |
| [[knowledge/Backend/DiscoveryAgent\|Discovery Agent]] | Parallel search, freshness engine |
| [[knowledge/Backend/AnalysisAgent\|Analysis Agent]] | Competitive benchmarking, procurement |
| [[knowledge/Backend/ReportAgent\|Report Agent]] | Flash/Max formatting, DOCX export |
| [architecture.md](../architecture.md) | Full architecture reference |
| [agents.md](../agents.md) | 8-agent specifications |
| [docs/htmlcg.md](../docs/htmlcg.md) | Presentation content & review |

---

## 📄 License

MIT — see [LICENSE](LICENSE)

---

## 👥 Contributors

| Role | Contributor |
|------|------------|
| Lead Developer & Architect | Profolio Team, Tata Motors Digital AI Labs |
| Backend Engineering | FastAPI + 8-Agent Orchestration |
| Frontend Engineering | React + TanStack (Unified Interface) |
| AI/ML Integration | Gemini + Groq + Neo4j GraphRAG |
| Documentation | Antigravity AI |
