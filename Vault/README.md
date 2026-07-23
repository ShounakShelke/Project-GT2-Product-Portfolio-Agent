# README.md

**Path:** `README.md`

# Project GT2 — Deep Research Product Portfolio Agent

> **Tata Motors Digital AI Labs** · Enterprise AI Platform · Phase 2 v0.2.0

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://react.dev)
[![Neo4j](https://img.shields.io/badge/Neo4j-5.x-008CC1?logo=neo4j)](https://neo4j.com)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 🚀 Overview

**GT2** is an enterprise-grade, AI-powered **Product Portfolio Intelligence Platform** for the commercial vehicle industry. It combines a 16-stage agentic research pipeline with a Neo4j Knowledge Graph, GraphRAG hybrid retrieval, and a ChatGPT-inspired UI to deliver instant, evidence-grounded answers about OEM portfolios, competitive benchmarking, procurement decisions, and fleet intelligence.

Built for **Tata Motors Digital AI Labs**, GT2 covers India's entire commercial vehicle ecosystem — Tata Motors CV, Ashok Leyland, BharatBenz, Eicher, Mahindra, Volvo, Scania, MAN, Force Motors, Piaggio, and more.

---

## ✨ Features

- 🧠 **16-Stage Agentic Pipeline** — Query classification → Neo4j search → Planning → Discovery → Reading → Extraction → Recovery → Validation → Conflict Resolution → Persistence → KG Update → Retrieval → Competitive Analysis → Procurement → Decision → Report
- 🕸️ **Neo4j Knowledge Graph** — Persistent intelligence that grows with every query
- 🔍 **GraphRAG Hybrid Retrieval** — Combines vector similarity + graph traversal + structured lookup
- 📊 **Portfolio Generator** — DOCX portfolio reports with full specs for any OEM
- 🤖 **Multi-LLM Routing** — Gemini 2.0 Flash (primary) + Groq LLaMA (fallback)
- 🌐 **Multi-Source Search** — Tavily + Firecrawl + Google CSE with 5-tier evidence hierarchy
- 💡 **MaxThinking Mode** — Extended Gemini reasoning budget for complex queries
- 🔄 **Continuous Ingestion** — Automatic re-crawl and Knowledge Graph evolution
- ⚡ **Streaming Responses** — Real-time NDJSON streaming with step-by-step logs
- 🎯 **Suggested Prompts** — Curated starter queries on the Hero page

---

## 📸 Screenshots

> See `docs/Product Portfolio Agent Demo.mp4` for a full walkthrough.

| Hero Page | Chat Interface | Portfolio Report |
|-----------|---------------|-----------------|
| Suggested prompts, model selector | 16-stage streaming pipeline | DOCX portfolio with full specs |

---

## ⚡ Quick Start

```bash
# 1. Clone or unzip the project
# 2. Configure environment
cp apps/backend/.env.example apps/backend/.env
# Edit .env and add your API keys

# 3. Run everything (Windows)
run.bat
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
- [`uv`](https://github.com/astral-sh/uv) (Python package manager)
- Neo4j Desktop (optional — system degrades gracefully without it)

### Backend
```bash
cd apps/backend
uv sync
uv run python -m uvicorn app.main:app --reload --port 8000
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
│   ├── backend/          # FastAPI Python backend
│   └── frontend/         # React + Vite frontend
├── docs/                 # All documentation
├── config/               # Project-level configuration
├── scripts/              # Utility scripts
├── tests/                # Integration tests
├── deploy/               # Docker & CI/CD configs
├── data/                 # Data files & taxonomy
├── assets/               # Images and media
├── archive/              # Archived/legacy files
├── run.bat               # Windows launcher
├── run.sh                # Linux/Mac launcher
└── run.ps1               # PowerShell launcher
```

> See [`docs/FOLDER_STRUCTURE.md`](docs/FOLDER_STRUCTURE.md) for the complete annotated tree.

---

## 🏗 Architecture Preview

```mermaid
graph TB
    UI[React Frontend\nPort 5173] -->|NDJSON Stream| API[FastAPI Backend\nPort 8000]
    API --> PIPE[16-Stage Research Pipeline]
    PIPE --> NEO[Neo4j Knowledge Graph]
    PIPE --> SQL[(SQLite Cache)]
    PIPE --> VEC[Vector Store\nSentence-Transformers]
    PIPE --> LLM{LLM Router}
    LLM -->|Primary| GEM[Gemini 2.0 Flash]
    LLM -->|Fallback| GRQ[Groq LLaMA 3.3]
    PIPE --> SRCH{Search Router}
    SRCH --> TAV[Tavily]
    SRCH --> FIR[Firecrawl]
    SRCH --> GSE[Google CSE]
```

---

## 🔧 Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend Framework | FastAPI 0.111 + Uvicorn |
| Language (Backend) | Python 3.11+ |
| ORM | SQLAlchemy 2.x (async) |
| Database | SQLite + aiosqlite |
| Knowledge Graph | Neo4j 5.x |
| Vector Store | sentence-transformers (local) |
| LLM Primary | Google Gemini 2.0 Flash |
| LLM Fallback | Groq LLaMA 3.3-70b |
| Search Primary | Tavily |
| Search Secondary | Firecrawl |
| Search Tertiary | Google Custom Search |
| Frontend Framework | React 18 + Vite |
| Language (Frontend) | TypeScript |
| Routing | TanStack Router v1 |
| State/Data | TanStack Query v5 |
| Styling | TailwindCSS v4 |
| Animations | Framer Motion |
| UI Components | shadcn/ui + Radix UI |
| DOCX Generation | python-docx |

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [MASTER_DOCUMENTATION.md](docs/MASTER_DOCUMENTATION.md) | Complete technical reference |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture with diagrams |
| [API_REFERENCE.md](docs/API_REFERENCE.md) | All 27 API endpoints |
| [DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) | SQLite + Neo4j schemas |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Local, Docker, production deployment |
| [ENVIRONMENT.md](docs/ENVIRONMENT.md) | All environment variables |
| [SECURITY.md](docs/SECURITY.md) | Security review and recommendations |
| [PERFORMANCE.md](docs/PERFORMANCE.md) | Benchmarks and optimization |
| [TEST_REPORT.md](docs/TEST_REPORT.md) | Testing summary and coverage |
| [BUG_FIX_REPORT.md](docs/BUG_FIX_REPORT.md) | Change log and fixes |
| [demo.md](docs/demo.md) | 15-minute demo script |
| [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common errors and solutions |
| [ROADMAP.md](docs/ROADMAP.md) | Future development plans |
| [CONTRIBUTING.md](docs/CONTRIBUTING.md) | Developer onboarding guide |
| [FINAL_PROJECT_REPORT.md](FINAL_PROJECT_REPORT.md) | Executive summary |

---

## 📄 License

MIT — see [LICENSE](LICENSE)

---

## 👥 Contributors

| Role | Contributor |
|------|------------|
| Lead Developer & Architect | GT2 Team, Tata Motors Digital AI Labs |
| Backend Engineering | FastAPI + Agentic Pipeline |
| Frontend Engineering | React + TanStack |
| AI/ML Integration | Gemini + Groq + GraphRAG |
| Documentation | Antigravity AI |
