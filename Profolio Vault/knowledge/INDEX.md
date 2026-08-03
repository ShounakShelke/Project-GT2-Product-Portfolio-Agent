---
title: "INDEX — Complete Document Map"
created: 2026-07-20
updated: 2026-07-29
tags: [index, navigation, sitemap, v0.3.0]
---

# 📑 Complete Document Index
> **Architecture Version:** Minimal 8-Agent (Phase 2 v0.3.0) — Legacy 16-stage pipeline archived.

---

## 🧠 AI Knowledge Base

| Document | Description |
|----------|-------------|
| [[knowledge/AI/Context\|Context]] | Project context and background |
| [[knowledge/AI/CurrentStatus\|Current Status]] | **Updated** — 8-agent consolidation complete |
| [[knowledge/AI/ImportantFiles\|Important Files]] | Key files to understand |
| [[knowledge/AI/DependencyMap\|Dependency Map]] | Updated agent dependency chains |
| [[knowledge/AI/FeatureRegistry\|Feature Registry]] | All features (model toggles removed) |
| [[knowledge/AI/FolderMap\|Folder Map]] | Annotated folder structure |
| [[knowledge/AI/CodingStandards\|Coding Standards]] | Coding conventions |
| [[knowledge/AI/Rules\|Rules]] | Development rules |
| [[knowledge/AI/KnownBugs\|Known Bugs]] | Existing bugs |
| [[knowledge/AI/LessonsLearned\|Lessons Learned]] | Development lessons |
| [[knowledge/AI/PromptTemplates\|Prompt Templates]] | Reusable AI prompts |
| [[knowledge/AI/ArchitectureSummary\|Architecture Summary]] | **Updated** — 8-agent overview |
| [[knowledge/AI/SystemOverview\|System Overview]] | Complete system overview |
| [[knowledge/AI/DevelopmentGuide\|Development Guide]] | How to develop |
| [[knowledge/AI/TechStack\|Tech Stack]] | Technology stack details |
| [[knowledge/AI/ProjectGlossary\|Project Glossary]] | Terminology |

---

## 🏗 Architecture

| Document | Description |
|----------|-------------|
| [[knowledge/Architecture/SystemArchitecture\|System Architecture]] | **Updated** — Full 8-agent pipeline with Mermaid |
| [[knowledge/Architecture/BackendArchitecture\|Backend Architecture]] | **Updated** — Orchestrator → Discovery → Analysis → Report |
| [[knowledge/Architecture/FrontendArchitecture\|Frontend Architecture]] | **Updated** — Unified interface (no V1/V2 toggle) |
| [[knowledge/Architecture/DatabaseArchitecture\|Database Architecture]] | Neo4j schema + JSON sync |
| [[knowledge/Architecture/DataFlow\|Data Flow]] | Confidence-gated routing data flows |
| [[knowledge/Architecture/DeploymentArchitecture\|Deployment Architecture]] | Deployment — Mermaid |
| [[knowledge/Architecture/FolderArchitecture\|Folder Architecture]] | **Updated** — New consolidated agent folder layout |
| [[knowledge/Architecture/ComponentArchitecture\|Component Architecture]] | Component hierarchy — Mermaid |

---

## ⚙️ Backend — 8 Consolidated Agents

> **Migration Complete**: 27+ legacy agents → 8 specialized agents. Old files archived under `archive/`.

| Document | Agent | Description |
|----------|-------|-------------|
| [[knowledge/Backend/OrchestratorAgent\|Orchestrator Agent]] | Agent 1 | Intent detection, confidence gating, routing |
| [[knowledge/Backend/DiscoveryAgent\|Discovery Agent]] | Agent 2 | Parallel web search, 30-day freshness engine |
| [[knowledge/Backend/AnalysisAgent\|Analysis Agent]] | Agent 3 | Competitive benchmarking, procurement optimization |
| [[knowledge/Backend/ReportAgent\|Report Agent]] | Agent 4 | Flash/Max formatting, DOCX export |
| [[knowledge/Backend/KnowledgeGraphAgent\|Knowledge Graph Agent]] | Agent 5 | Neo4j MERGE upserts, schema enforcement, JSON sync |
| [[knowledge/Backend/MonitoringAgent\|Monitoring Agent]] | Agent 6 | Token tracking, cost analytics, budget alerts |
| [[knowledge/Backend/UtilityAgent\|Utility Agent]] | Agent 7 | Health checks, WebSocket progress, error handling |
| [[knowledge/Backend/TokenTracker\|Token Tracker]] | Agent 8 | Budget enforcement, model auto-routing |
| [[knowledge/Backend/APIRoutes\|API Routes]] | Routes | FastAPI endpoints → OrchestratorAgent |
| [[knowledge/Backend/BackendConfig\|Backend Config]] | Core | Environment configuration |

### Deprecated / Archived Agents
> These have been merged into the 8 agents above. Source code lives in `archive/Chatbot_v2/`.

| Old Agent | Merged Into |
|-----------|-------------|
| `research_agent.py` | `orchestrator.py` |
| `query_router.py` | `orchestrator.py` |
| `planner.py` | `orchestrator.py` |
| `validation.py` | `orchestrator.py` |
| `conflict_resolution.py` | `orchestrator.py` |
| `crawler_agent.py` | `discovery.py` |
| `oem_discovery_agent.py` | `discovery.py` |
| `extraction.py` | `discovery.py` |
| `competitive_analysis.py` | `analysis.py` |
| `procurement_analysis.py` | `analysis.py` |
| `report_agent.py` | `report.py` |
| `portfolio_v2_agent.py` | `report.py` (class removed) |
| `response_style.py` | `report.py` |

---

## 🎨 Frontend

| Document | Description |
|----------|-------------|
| [[knowledge/Frontend/Pages\|Pages]] | All application routes |
| [[knowledge/Frontend/Components\|Components]] | **Updated** — ChatInput & Hero (model toggle removed) |
| [[knowledge/Frontend/Hooks\|Hooks]] | Custom React hooks |
| [[knowledge/Frontend/Utilities\|Utilities]] | Utility functions |
| [[knowledge/Frontend/Routing\|Routing]] | TanStack Router setup |
| [[knowledge/Frontend/StateManagement\|State Management]] | **Updated** — Workspace context (no V1/V2/maxThinking state) |
| [[knowledge/Frontend/Theme\|Theme]] | Design system & theming |

---

## 🗄 Database

| Document | Description |
|----------|-------------|
| [[knowledge/Database/SQLite\|SQLite Database]] | SQLite schema & models |
| [[knowledge/Database/Neo4j\|Neo4j Knowledge Graph]] | **Updated** — Schema, MERGE Cypher patterns, confidence scoring |
| [[knowledge/Database/Relationships\|Relationships]] | OEM → Product → Spec → Dealer entity relationships |
| [[knowledge/Database/IndexesData\|Indexes]] | Unique constraints enforced at startup by KnowledgeGraphAgent |
| [[knowledge/Database/Schema\|Schema]] | Complete schema reference |

---

## ✨ Features

| Document | Status | Description |
|----------|--------|-------------|
| [[knowledge/Features/AgenticPipeline\|8-Agent Pipeline]] | ✅ Active | Orchestrator-driven, confidence-gated |
| [[knowledge/Features/KnowledgeGraph\|Knowledge Graph]] | ✅ Active | Neo4j-first retrieval with MERGE upserts |
| [[knowledge/Features/GraphRAG\|GraphRAG Retrieval]] | ✅ Active | Hybrid graph + vector retrieval |
| [[knowledge/Features/PortfolioGenerator\|Portfolio Generator]] | ✅ Active | DOCX report generation (Flash / Max) |
| [[knowledge/Features/MultiLLMRouting\|Multi-LLM Routing]] | ✅ Active | Gemini primary + Groq fallback |
| [[knowledge/Features/MultiSourceSearch\|Parallel Search]] | ✅ Active | Tavily → Google CSE → Bing via asyncio.gather |
| [[knowledge/Features/FreshnessEngine\|Freshness Engine]] | ✅ Active | 30-day cache, no duplicate crawls |
| [[knowledge/Features/StreamingResponses\|Streaming Responses]] | ✅ Active | Real-time NDJSON + WebSocket progress |
| [[knowledge/Features/TokenBudgetManager\|Token Budget Manager]] | ✅ Active | Hard limits, auto-model switching |
| [[knowledge/Features/ChatbotV2\|Chatbot V2]] | 🗃 Archived | Merged into OrchestratorAgent |
| [[knowledge/Features/ModelToggle\|Model Toggle (V1/V2)]] | ❌ Removed | Unified interface replaces this |

---

## 📈 Development

| Document | Description |
|----------|-------------|
| [[knowledge/Development/Roadmap\|Roadmap]] | Future plans |
| [[knowledge/Development/TODO\|TODO]] | Pending tasks |
| [[knowledge/Development/CurrentSprint\|Current Sprint]] | **Updated** — Phase 2 consolidation complete |
| [[knowledge/Development/Completed\|Completed]] | 8-agent migration, frontend simplification |
| [[knowledge/Development/VersionHistory\|Version History]] | v0.3.0 — Minimal Agentic Architecture |

---

## 🚀 Deployment

| Document | Description |
|----------|-------------|
| [[knowledge/Deployment/Docker\|Docker]] | Docker configuration |
| [[knowledge/Deployment/DockerCompose\|Docker Compose]] | Multi-service setup |
| [[knowledge/Deployment/Environment\|Environment]] | Environment variables |

---

## ⚖️ Architecture Decisions

| Document | Description |
|----------|-------------|
| [[knowledge/Decisions/ADR-001\|ADR-001]] | ~~16-stage pipeline~~ → 8-agent minimal architecture |
| [[knowledge/Decisions/ADR-002\|ADR-002]] | Neo4j-First with confidence gates (≥95% / <80%) |
| [[knowledge/Decisions/ADR-003\|ADR-003]] | Unified frontend — removed model version toggles |

---

## 📚 References

| Document | Description |
|----------|-------------|
| [[knowledge/References/Links\|Links]] | External resource links |
| [[knowledge/References/Licenses\|Licenses]] | Third-party licenses |

---

*Navigation hub for the Profolio Obsidian Vault. All wiki-links use Obsidian format for easy graph traversal.*  
*Last updated: 2026-07-29 · Architecture: Minimal 8-Agent (v0.3.0)*
