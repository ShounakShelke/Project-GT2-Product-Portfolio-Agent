# PROJECT_HANDOVER_MASTER.md

**Path:** `archive\Agent Chatbot\PROJECT_HANDOVER_MASTER.md`

# PROJECT HANDOVER MASTER DOCUMENT

---

**Document Title:** OEM Product Portfolio Intelligence Agent — Project Handover  
**Version:** 1.0.0  
**Date:** 2026-07-03  
**Classification:** Internal — Technical Handover  
**Prepared By:** AI Solutions Architecture Team  
**Reviewed By:** Senior Engineering Lead  
**Status:** Active / In Production  

---

## TABLE OF CONTENTS

1. [Executive Summary](#1-executive-summary)
2. [Project Overview & Vision](#2-project-overview--vision)
3. [Business Problem Statement](#3-business-problem-statement)
4. [System Goals](#4-system-goals)
5. [Current State Architecture](#5-current-state-architecture)
6. [Future Vision](#6-future-vision)
7. [Functional Architecture](#7-functional-architecture)
8. [Technical Architecture](#8-technical-architecture)
9. [System Components](#9-system-components)
10. [Agent Architecture](#10-agent-architecture)
11. [Multi-Agent Topology](#11-multi-agent-topology)
12. [End-to-End Data Flow](#12-end-to-end-data-flow)
13. [Query Processing Flow](#13-query-processing-flow)
14. [Knowledge Graph Architecture](#14-knowledge-graph-architecture)
15. [RAG Architecture](#15-rag-architecture)
16. [Data Collection Pipeline](#16-data-collection-pipeline)
17. [Memory Architecture](#17-memory-architecture)
18. [Database Architecture](#18-database-architecture)
19. [Neo4j Architecture](#19-neo4j-architecture)
20. [SQLite Architecture](#20-sqlite-architecture)
21. [Vector Database Architecture](#21-vector-database-architecture)
22. [Workflow & Orchestration](#22-workflow--orchestration)
23. [Tools & Integrations](#23-tools--integrations)
24. [Agent Specifications](#24-agent-specifications)
25. [State Management](#25-state-management)
26. [Routing Logic](#26-routing-logic)
27. [Handover Protocol](#27-handover-protocol)
28. [Evaluation Framework](#28-evaluation-framework)
29. [Safety & Guardrails](#29-safety--guardrails)
30. [Monitoring & Telemetry](#30-monitoring--telemetry)
31. [Testing Strategy](#31-testing-strategy)
32. [Deployment Architecture](#32-deployment-architecture)
33. [Future Roadmap](#33-future-roadmap)
34. [Changelog](#34-changelog)
35. [Appendices](#35-appendices)

---

## 1. EXECUTIVE SUMMARY

### 1.1 Elevator Pitch

The **OEM Product Portfolio Intelligence Agent** is a production-grade, multi-layer AI-powered chatbot that enables fleet operators, market analysts, and commercial vehicle (CV) industry stakeholders to instantly query, compare, analyze, and receive intelligent reports on the full product portfolio of **34 global and Indian OEMs** (Original Equipment Manufacturers) operating in the commercial vehicle sector.

This system transforms what was previously a manual, time-consuming research effort — involving browsing dozens of OEM websites, downloading brochures, and compiling spreadsheets — into a **sub-second, conversational, citation-backed intelligence experience**.

---

### 1.2 Core Problem Solved

Commercial vehicle market research has historically been fragmented and manual. Analysts needed to:

- Visit 34+ OEM websites separately
- Parse technical PDFs and brochures manually
- Compile product specifications into spreadsheets
- Perform segment-wise competitive comparisons by hand
- Update data monthly for pricing and new model launches

This system **eliminates all of these inefficiencies** by integrating a structured local knowledge base, a live web search layer, a knowledge graph, and a suite of specialized AI agents orchestrated into a single intelligent interface.

---

### 1.3 Why This Project Exists

The CV industry is undergoing a rapid transformation driven by electrification, FAME-II subsidies, BS6/BS6 Phase II emission norms, and aggressive new entrant strategies. **Tata Motors CV (TMCV)** requires a continuous competitive intelligence feed to:

- Monitor competitor product launches and discontinuations
- Evaluate segment-wise positioning vs. rivals
- Identify portfolio gaps and recommend strategic responses
- Generate stakeholder-ready reports on demand

---

### 1.4 Business Value

| Value Driver | Impact |
|---|---|
| Research Time Reduction | From 3–5 hours per OEM to under 60 seconds |
| Coverage | 34 OEMs, 7 vehicle segments, 200+ products |
| Freshness | Live enrichment via Tavily + DuckDuckGo web search |
| Accuracy | Multi-layer validation with source citations |
| Scalability | Caching layer prevents redundant API calls |
| Cost Efficiency | ~6 Tavily credits per OEM (paid search kept minimal) |

---

### 1.5 Key Features

- **Conversational Q&A** — Natural language queries about any OEM, product, or segment
- **Product Catalog Generation** — Structured JSON catalog of any OEM's full product line with segment, payload, GVW, and pricing
- **Segment-Wise Competitive Comparison** — Automated SWOT analysis vs. Tata Motors CV across SCV, LCV, ICV, MCV, HCV, Bus, and EV segments
- **New Model Intelligence** — Upcoming model launch tracking with tentative dates and citations
- **Customer Sentiment Analysis** — Aggregated sentiment from Tavily, Reddit, and Exa semantic search
- **Portfolio Recommendations** — Actionable gap analysis and strategic recommendations
- **Multi-OEM Comparative Reports** — Side-by-side product and financial comparisons
- **Knowledge Graph Queries** — Neo4j-backed relationship traversal between OEMs, technologies, and segments
- **Live Web Enrichment** — Tavily + DuckDuckGo enrichment when local data is insufficient

---

### 1.6 Technologies Used

| Layer | Technology |
|---|---|
| Primary LLM | Google Gemini 2.0 Flash |
| Fallback LLM | Groq LLaMA-3.3-70B Versatile |
| Comparative LLM | Gemini 1.5 Flash (REST API) |
| Web Search (Primary) | Tavily (Advanced Search, 2 credits/call) |
| Web Search (Enrichment) | DuckDuckGo Search (DDGS, free) |
| Semantic Search | Exa AI |
| Knowledge Graph | Neo4j (AsyncDriver) |
| Local Knowledge Store | JSON (Company_Product_Details_KG.json) |
| Relational Cache | SQLite |
| Knowledge Base Cache | Databricks Delta Table (cir_knowledge_base) |
| LLM Orchestration (batch) | Databricks Foundation Model API (Claude) |
| API Framework | FastAPI + Pydantic |
| Embedding Model | Configurable via ENV (EMBEDDING_MODEL) |
| Deduplication | Levenshtein Distance |
| Language | Python 3.11+ |

---

### 1.7 Architecture Style

The system follows a **Layered Agentic Architecture** with:

- A **3-Layer Data Pipeline**: Local JSON → Knowledge Base Cache → Live Web Search
- A **Multi-Agent Topology** with specialized agents for research, comparison, validation, recommendation, and formatting
- A **RAG (Retrieval-Augmented Generation)** pattern for grounding LLM responses in real product data
- A **Knowledge Graph** (Neo4j) for relationship-rich product traversal
- A **Caching-First** strategy to minimize redundant API costs

---

### 1.8 Current Status

- **Phase 1 (Complete):** Core chatbot with local DB, Gemini/Groq LLM, Tavily enrichment, OEM registry for 34 companies
- **Phase 2 (Complete):** Product Portfolio Agent with 6-subsection report generation, Databricks KB caching, Claude LLM formatting
- **Phase 3 (Complete):** Graph Service (Neo4j), Graph Sync, Validation, Verification, Sentiment Analysis, Comparative Engine, Recommendation Engine
- **Phase 4 (In Progress):** Full REST API (FastAPI), vector embedding pipeline, production-grade deployment

---

## 2. PROJECT OVERVIEW & VISION

### 2.1 Vision Statement

> *"To be the single source of truth for commercial vehicle market intelligence — enabling any analyst, engineer, or executive to get instant, accurate, cited, and actionable product intelligence on any OEM in the global CV market."*

---

### 2.2 Long-Term Goals

1. **Universal OEM Coverage** — Expand from 34 OEMs to 100+ global and regional CV manufacturers
2. **Real-Time Data Feeds** — Integrate direct OEM data feeds, press releases, and regulatory filings
3. **Predictive Intelligence** — Use historical product launch patterns to predict future launches
4. **Financial Intelligence Layer** — Integrate stock performance, earnings calls, and analyst reports
5. **Fleet Operator Mode** — Allow fleet managers to ask operational queries (TCO, maintenance schedules, financing options)
6. **Regulatory Intelligence** — Automated BS norm compliance tracking per product
7. **Multi-Language Support** — Hindi, Tamil, Telugu, and other regional languages for India market

---

### 2.3 Problems Solved

| Problem | Solution |
|---|---|
| Manual OEM research taking hours | Automated 3-layer pipeline delivers answers in seconds |
| Data fragmentation across 34 OEM websites | Unified structured JSON knowledge base + KG |
| No competitive benchmarking tool | Automated segment-wise comparison vs. TMCV baseline |
| Stale product data | Tavily live web enrichment at query time |
| No citation tracking | All answers include source URLs and confidence scores |
| API cost overruns | Databricks Delta Table caching prevents redundant calls |

---

### 2.4 Scope

**In Scope:**
- 34 registered OEMs in the Indian and global CV market
- 7 vehicle segments: SCV, LCV, ICV, MCV, HCV, BUS, EV
- Product catalog: name, segment, payload, GVW, price, passengers, range
- Competitive analysis vs. Tata Motors CV (TMCV) as benchmark
- Upcoming model launches and new product tracking
- Customer sentiment aggregation
- Knowledge graph relationship traversal
- Web enrichment via Tavily and DuckDuckGo

**Out of Scope:**
- Passenger car market (only commercial vehicles)
- Two-wheeler segment
- Used vehicle market analysis
- Individual vehicle pricing negotiations
- Customer-facing public deployment (internal tool only)
- Real-time stock market integration (Phase 4+)

---

### 2.5 Non-Functional Requirements

| NFR | Requirement |
|---|---|
| Response Latency (cached) | < 2 seconds |
| Response Latency (live search) | < 30 seconds |
| Availability | 99.5% (local DB always available even if APIs fail) |
| Accuracy | ≥ 85% confidence score on structured data |
| Scalability | Horizontal: multiple Python workers; cache layer decouples load |
| Security | API keys in .env, never in code; Databricks token-based auth |
| Maintainability | Modular file-per-service architecture |
| Observability | Structured JSON error output to terminal/log |

---

## 3. BUSINESS PROBLEM STATEMENT

### 3.1 User Pain Points

**Analyst / Researcher:**
- Must visit 34 separate OEM websites to compile a product comparison
- Websites are inconsistently structured — some have brochures, others have interactive configurators
- PDFs are not machine-readable; require manual copy-paste into spreadsheets
- Data becomes stale immediately after publishing; no alert system for changes
- Segment-wise comparison requires domain expertise to classify products

**Fleet Operator:**
- Cannot quickly determine which OEM offers the best payload/GVW ratio for a specific route
- Cannot compare TCO (Total Cost of Ownership) across OEMs without extensive manual calculation
- No single tool explains upcoming models to factor into fleet renewal cycles

**Product Manager / TMCV Strategy Team:**
- Cannot get a real-time view of competitor product launches
- No automated SWOT analysis against competitor segments
- Gap analysis requires multiple analyst-days of effort per quarter

---

### 3.2 Existing Limitations

| Limitation | Impact |
|---|---|
| No structured product database for competing OEMs | Manual spreadsheet effort; error-prone |
| No relationship modeling between OEM, technology, and segment | Cannot ask "Which OEMs sell electric HCVs?" efficiently |
| No NLP interface | Analysts need SQL/Excel skills to query data |
| No citation tracking | Research results are not auditable or trustworthy |
| No automated update mechanism | Data is always stale after initial collection |

---

### 3.3 Why an AI Agent System Is Required

A traditional database query tool is insufficient because:

1. **Queries are ambiguous and natural language** — "What are Ashok Leyland's strongest trucks?" cannot be expressed in SQL alone
2. **Context is required** — Answering "Is the U-Truck better than Tata Prima?" requires knowing both products' segment, payload, price, and market positioning simultaneously
3. **Reasoning is required** — Drawing a "strong" or "weak" competitive conclusion requires synthesis, not just retrieval
4. **Data is incomplete** — No single source has all 34 OEMs' complete product catalogs; live web search must fill gaps
5. **Multi-step workflows are needed** — A portfolio report requires search → extraction → formatting → citation → validation as a sequential agentic pipeline

---

### 3.4 Why RAG Is Required

**Retrieval-Augmented Generation (RAG)** is essential because:

- LLMs hallucinate product specifications if not grounded in real data
- The local JSON database provides authoritative ground truth
- Context windows are limited — the full 34-OEM dataset cannot fit in one LLM call
- RAG enables **selective, relevant context injection** — only the OEM(s) relevant to the query are injected
- Source citations are naturally produced by RAG (the retrieved chunk URL becomes the citation)

---

### 3.5 Why Knowledge Graph Is Required

A **Knowledge Graph (Neo4j)** is required because:

- Product relationships are **complex and multi-dimensional**: OEM → Brand → Product → Segment → Technology → Market
- Graph traversal enables queries like: "Which OEMs use LFP batteries AND compete in the HCV segment?"
- Relationship refresh (via Cypher) keeps derived properties like `technology_profile` and `segment_profile` synchronized
- Graph change detection (SHA-256 fingerprinting) enables incremental updates without full re-ingestion

---

### 3.6 Why Agentic AI Is Required

A single monolithic LLM call cannot:

- Plan and route a query to the right data source
- Execute multi-step search pipelines (Tavily → DDG → LLM → Validate → Cache → Format)
- Maintain conversation state across turns
- Handle tool failures gracefully with fallbacks
- Coordinate parallel search tracks (Catalog + New Models + Comparison simultaneously)

**Agentic AI** with specialized, loosely-coupled agents solves all of these by distributing responsibilities.

---

## 4. SYSTEM GOALS

### 4.1 Scalability

The system is designed to scale both horizontally and vertically:

- **Horizontal Scaling:** Multiple Python worker processes can serve concurrent chatbot sessions; the shared local JSON database is read-only at runtime, requiring no locking
- **Vertical Scaling:** The Databricks Delta Table cache (`cir_knowledge_base`) absorbs repetitive portfolio requests — the first request for a company populates the cache; all subsequent requests within the update cycle are served from cache at near-zero cost
- **API Key Rotation:** The `WebSearcher` class rotates across 5 Tavily API keys; a new key is tried on every failure, extending effective rate limits
- **Thread Safety:** All global URL deduplication in `search_pipeline.py` uses `threading.Lock()` to support multi-threaded concurrent searches

---

### 4.2 Explainability

Every answer produced by the system is designed to be auditable:

- **Source Citations:** Every search result includes `title`, `url`, and content snippet; citations are formatted and attached to the final report
- **Confidence Scores:** The `VerificationAgent` computes a 0–100 score based on data completeness (name, payload, GVW, price, application) and source authority rank
- **Subsection Attribution:** Each of the 6 report subsections is generated independently with its own sources list
- **Validation Status Tags:** Products are tagged as `VERIFIED`, `PARTIAL`, or `REJECTED` based on evidence weight and source domain matching

---

### 4.3 Accuracy

Accuracy is enforced at multiple layers:

- **Layer 1 — Local JSON Ground Truth:** The `Company_Product_Details_KG.json` serves as the authoritative baseline; answers prioritize this data
- **Layer 2 — Source Domain Matching:** The `FactValidator` rejects facts sourced from domains that don't match the expected OEM domain
- **Layer 3 — Plausibility Checks:** Numeric fields (payload, GVW) are range-validated; application fields must meet minimum length; image URLs cannot be logos or banners
- **Layer 4 — Levenshtein Deduplication:** Products with name edit distance ≤ 2 are merged, with the higher-confidence record winning
- **Layer 5 — LLM Grounding:** System prompt explicitly instructs the LLM to say "data not available" rather than guessing

---

### 4.4 Traceability

All data in the system is traceable:

- Every KB row has `source_type`, `source_name`, `updated_at`, `version`, `confidence_score`, and `is_active` fields
- The `GraphSyncService` maintains a SHA-256 fingerprint state file recording when each source JSON was last ingested
- Structured JSON error blocks include `stage`, `type`, `message`, `traceback`, and `timestamp`
- Search results carry `source` tags indicating whether they came from Tavily or DuckDuckGo

---

### 4.5 Extensibility

The system is built for extension:

- **New OEM onboarding:** Add an entry to `KNOWN_OEMS` and `OEM_ALIASES`; the system automatically handles queries for the new company
- **New LLM provider:** The `LLMClient` class has pluggable primary/fallback providers; adding a new provider requires implementing two methods
- **New subsections:** The 6-subsection KB structure in `knowledge_base.py` can be extended with new `_SUB_*` constants
- **New agents:** Each agent is a self-contained module with clearly defined inputs and outputs; new agents are added without modifying existing ones
- **New search tracks:** `search_pipeline.py` implements tracks A, B, C; Track D, E can be added following the same pattern

---

### 4.6 Modularity

The codebase is organized into single-responsibility modules:

| Module | Single Responsibility |
|---|---|
| `chatbot.py` | Terminal chatbot session, OEM registry, query routing, LLM client |
| `product_portfolio_agent.py` | Orchestration of 6-subsection portfolio report |
| `search_pipeline.py` | Tavily + DDG multi-track search |
| `knowledge_base.py` | KB cache read/write |
| `llm_formatter.py` | LLM-based content formatting |
| `comparative_engine.py` | Segment-wise SWOT comparison vs. TMCV |
| `recommendation_engine.py` | Portfolio gap analysis and recommendations |
| `sentiment_service.py` | Multi-source sentiment aggregation |
| `validation.py` | Fact validation and product verification |
| `verification.py` | Confidence scoring and deduplication |
| `graph_service.py` | Neo4j async connection, TTL cache, Cypher execution |
| `graph_sync.py` | Change detection and incremental graph ingestion |
| `config.py` | All constants, aliases, API keys, dataclasses |

---

### 4.7 Cost Efficiency

Cost is managed through a deliberate credit budget:

| Search Track | Depth | Tavily Credits |
|---|---|---|
| Track A — Product Catalog | Advanced | 2 |
| Track B — New Models | Advanced | 2 (max) |
| Track C — Segment Comparison | Advanced | 2 |
| DuckDuckGo Enrichment | N/A | 0 (free) |
| **Total per company** | | **~6 credits** |

The Databricks KB cache ensures that the 6-credit spend occurs **at most once per update cycle (monthly)** per company.

---

### 4.8 Offline Capability

The system degrades gracefully in offline/constrained environments:

- The `LocalDB` class loads `Company_Product_Details_KG.json` at startup; all OEM lookups and product queries function fully without any API calls
- If Tavily is unavailable, the chatbot continues operating from local context only
- If all LLM providers fail, the system returns a structured JSON error block rather than crashing
- The Neo4j `TTLQueryCache` serves cached graph results for 5 minutes without hitting the database

---

### 4.9 Incremental Learning

The system supports incremental knowledge updates:

- **GraphSyncService:** Uses SHA-256 fingerprinting to detect when source JSON files have changed; only re-ingests when content has actually changed
- **KB Cache Versioning:** The knowledge base table stores `version` and `updated_at`; cache reads always fetch the latest version
- **KB Update Frequency:** Set to `monthly` by default; can be adjusted per company or subsection
- **Relationship Refresh:** The `RELATIONSHIP_REFRESH` Cypher query re-derives `technology_profile` and `segment_profile` properties on demand without requiring full node re-creation

---

## 5. CURRENT STATE ARCHITECTURE

### 5.1 Architecture Overview

The system is composed of five logical layers stacked from the user interface down to the data store:

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                           │
│          Terminal Chatbot / FastAPI REST Endpoints              │
├─────────────────────────────────────────────────────────────────┤
│                    QUERY INTELLIGENCE LAYER                     │
│    OEM Resolver → Query Classifier → Context Builder           │
├─────────────────────────────────────────────────────────────────┤
│                    AGENT ORCHESTRATION LAYER                    │
│  Portfolio Agent → Search Pipeline → Comparative → Recommender │
├─────────────────────────────────────────────────────────────────┤
│                    AI / LLM LAYER                               │
│    Gemini 2.0 Flash (Primary) → Groq LLaMA-3.3-70B (Fallback) │
│    Claude via Databricks (Batch Formatting)                     │
├─────────────────────────────────────────────────────────────────┤
│                    DATA LAYER                                   │
│  JSON KG | Neo4j Graph | SQLite | Delta Table KB | Tavily/DDG  │
└─────────────────────────────────────────────────────────────────┘
```

---

### 5.2 Diagram Placeholder 1 — High-Level System Architecture

```text
╔══════════════════════════════════════════════════════════════╗
║         [HIGH-LEVEL SYSTEM ARCHITECTURE DIAGRAM]            ║
║                                                              ║
║  User (Terminal / REST Client)                              ║
║         │                                                    ║
║         ▼                                                    ║
║   ┌─────────────┐                                           ║
║   │ Input Layer │  (chatbot.py / main.py)                  ║
║   └─────┬───────┘                                           ║
║         │                                                    ║
║         ▼                                                    ║
║   ┌─────────────────┐                                       ║
║   │  OEM Resolver + │  (OEM_ALIASES, KNOWN_OEMS)           ║
║   │  Query Planner  │                                       ║
║   └─────┬───────────┘                                       ║
║         │                                                    ║
║    ┌────┴─────────────────────────┐                         ║
║    │                              │                          ║
║    ▼                              ▼                          ║
║ ┌──────────┐              ┌─────────────────┐               ║
║ │ LocalDB  │              │ Portfolio Agent │               ║
║ │ (JSON KG)│              │ (search+format) │               ║
║ └────┬─────┘              └────────┬────────┘               ║
║      │                    ┌────────┴──────────────┐         ║
║      │                    │                       │          ║
║      │                ┌───▼───┐           ┌───────▼──┐      ║
║      │                │Tavily │           │  DDG     │      ║
║      │                │Search │           │  Search  │      ║
║      │                └───┬───┘           └───┬──────┘      ║
║      │                    └────────┬──────────┘             ║
║      │                    ┌────────▼────────┐               ║
║      │                    │  LLM Formatter  │               ║
║      │                    │  (Claude/Gemini)│               ║
║      │                    └────────┬────────┘               ║
║      ▼                             ▼                         ║
║   ┌─────────────────────────────────────┐                   ║
║   │         LLM Client Layer            │                   ║
║   │   Gemini 2.0 Flash → Groq Fallback │                   ║
║   └──────────────────┬──────────────────┘                   ║
║            ┌──────────┴──────────┐                          ║
║            │                     │                           ║
║   ┌────────▼──────┐    ┌────────▼────────┐                 ║
║   │  Validation   │    │  Comparative    │                  ║
║   │  Agent        │    │  Engine (TMCV)  │                  ║
║   └────────┬──────┘    └────────┬────────┘                 ║
║            └──────────┬──────────┘                          ║
║              ┌────────▼────────┐                            ║
║              │  Final Response │                            ║
║              └─────────────────┘                            ║
║                                                              ║
║  ► INSERT HIGH-LEVEL ARCHITECTURE DIAGRAM IMAGE HERE ◄      ║
╚══════════════════════════════════════════════════════════════╝
```

---

### 5.3 Current Modules Summary

| Module | File | Purpose |
|---|---|---|
| Input Layer | `chatbot.py` | UTF-8 setup, .env loading, package auto-install |
| OEM Registry | `chatbot.py` | 34 OEM canonical names + alias resolution |
| Local Database | `chatbot.py` (LocalDB) | JSON KG loading, product indexing, context building |
| Web Search Layer | `chatbot.py` (WebSearcher) | Tavily multi-key rotation, result formatting |
| LLM Client | `chatbot.py` (LLMClient) | Gemini primary + Groq fallback with exponential backoff |
| Portfolio Agent | `product_portfolio_agent.py` | 6-subsection report orchestration with KB caching |
| Search Pipeline | `search_pipeline.py` | 3-track Tavily + DDG search with URL dedup |
| KB Cache | `knowledge_base.py` | Delta Table read/write, subsection management |
| LLM Formatter | `llm_formatter.py` | Claude-based structured output formatting |
| Config | `config.py` | All constants, aliases, rate limiters, Spark integration |
| Graph Service | `graph_service.py` | Neo4j async connection + TTL query cache |
| Graph Sync | `graph_sync.py` | SHA-256 change detection, incremental ingestion |
| Comparative Engine | `comparative_engine.py` | TMCV benchmark comparison via Gemini REST API |
| Recommendation Engine | `recommendation_engine.py` | Portfolio gap analysis via Gemini REST API |
| Sentiment Service | `sentiment_service.py` | Multi-source sentiment aggregation (Tavily/Reddit/Exa) |
| Validation | `validation.py` | Fact validation, source matching, plausibility |
| Verification | `verification.py` | Confidence scoring, Levenshtein deduplication |

---

## 6. FUTURE VISION

### 6.1 Near-Term (3–6 Months)

- Complete FastAPI REST layer with OpenAPI documentation
- Implement full vector embedding pipeline for semantic search across product descriptions
- Add streaming LLM responses for better UX
- Build a web dashboard (React or Streamlit) for business users
- Implement batch portfolio refresh for all 34 OEMs with scheduled Databricks jobs

### 6.2 Medium-Term (6–18 Months)

- Expand OEM coverage to 100+ global CV manufacturers
- Integrate regulatory intelligence: BS6 Phase II, EU Euro 7, EPA norms
- Add financial intelligence: revenue, EBITDA, market share trends
- Multi-language support (Hindi, Tamil, Kannada)
- Self-improving knowledge graph: auto-extract new products from crawled pages

### 6.3 Long-Term (18–36 Months)

- Real-time data feeds from OEM press rooms and regulatory bodies
- Predictive model launch forecasting using historical pattern analysis
- Customer/fleet operator-facing product recommendation engine
- Integration with procurement systems for fleet purchase advisory
- Autonomous agent: monitors competitor activity 24/7 and alerts on significant changes

---

## 7. FUNCTIONAL ARCHITECTURE

### 7.1 Functional Flow

The system processes every user query through the following functional stages:

```
User Query (Natural Language)
         │
         ▼
┌────────────────────┐
│  1. INPUT PARSING  │  ─── Detect OEM name, query type, segment intent
└────────┬───────────┘
         ▼
┌────────────────────┐
│  2. CLASSIFICATION │  ─── Chatbot Q&A / Portfolio Report / Comparison / Recommendation
└────────┬───────────┘
         ▼
┌────────────────────┐
│  3. PLANNING       │  ─── Select data sources: Local / KB / Web / Graph
└────────┬───────────┘
         ▼
┌────────────────────┐
│  4. RETRIEVAL      │  ─── LocalDB → KB Cache → Tavily → DDG → Graph
└────────┬───────────┘
         ▼
┌────────────────────┐
│  5. REASONING      │  ─── LLM synthesis with injected context
└────────┬───────────┘
         ▼
┌────────────────────┐
│  6. VALIDATION     │  ─── FactValidator + VerificationAgent + plausibility checks
└────────┬───────────┘
         ▼
┌────────────────────┐
│  7. GENERATION     │  ─── LLM Formatter → structured subsections
└────────┬───────────┘
         ▼
┌────────────────────┐
│  8. RESPONSE       │  ─── Terminal output / JSON / DOCX report
└────────────────────┘
```

---

### 7.2 Diagram Placeholder 2 — Functional Architecture

```text
╔══════════════════════════════════════════════════════════════╗
║          [FUNCTIONAL ARCHITECTURE DIAGRAM]                   ║
║                                                              ║
║  User Query → OEM Resolver → Intent Classifier              ║
║                                    │                         ║
║              ┌─────────────────────┤                         ║
║              │         │           │                         ║
║              ▼         ▼           ▼                         ║
║           Chatbot   Portfolio  Comparison                    ║
║           Q&A       Report     Mode                          ║
║              │         │           │                         ║
║              └────────►▼◄──────────┘                        ║
║                    Planning Layer                            ║
║                         │                                    ║
║         ┌───────────────┼───────────────┐                   ║
║         ▼               ▼               ▼                   ║
║     LocalDB       Tavily/DDG       Neo4j Graph              ║
║    (JSON KG)      Web Search        Service                  ║
║         └───────────────┼───────────────┘                   ║
║                         ▼                                    ║
║                   LLM Reasoning Layer                        ║
║              (Gemini Flash / Groq / Claude)                  ║
║                         │                                    ║
║                         ▼                                    ║
║              Validation & Verification                       ║
║                         │                                    ║
║                         ▼                                    ║
║                    LLM Formatter                             ║
║                (6-subsection report)                         ║
║                         │                                    ║
║                         ▼                                    ║
║              Final Response / Report                         ║
║                                                              ║
║  ► INSERT FUNCTIONAL ARCHITECTURE DIAGRAM IMAGE HERE ◄      ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 8. TECHNICAL ARCHITECTURE

### 8.1 Technical Stack Overview

```text
╔══════════════════════════════════════════════════════════════╗
║          [TECHNICAL DEPLOYMENT DIAGRAM]                      ║
║                                                              ║
║  ┌─────────────────────────────────────────────────┐        ║
║  │                 CLIENT TIER                     │        ║
║  │   Terminal CLI / REST HTTP Client / Web UI      │        ║
║  └───────────────────────┬─────────────────────────┘        ║
║                          │                                   ║
║  ┌───────────────────────▼─────────────────────────┐        ║
║  │              APPLICATION TIER (Python)           │        ║
║  │  chatbot.py | product_portfolio_agent.py         │        ║
║  │  FastAPI (main.py) | Pydantic schemas            │        ║
║  └──────┬──────────────────────────────┬────────────┘        ║
║         │                              │                     ║
║  ┌──────▼──────┐              ┌────────▼───────┐            ║
║  │ AI/LLM TIER │              │  SEARCH TIER   │            ║
║  │Gemini Flash │              │ Tavily API     │            ║
║  │Groq LLaMA   │              │ DuckDuckGo     │            ║
║  │Claude (DBX) │              │ Exa AI         │            ║
║  └─────────────┘              └────────────────┘            ║
║                                                              ║
║  ┌───────────────────────────────────────────────┐          ║
║  │               DATA TIER                       │          ║
║  │  ┌──────────┐ ┌────────┐ ┌────────────────┐  │          ║
║  │  │JSON KG   │ │ Neo4j  │ │SQLite / Delta  │  │          ║
║  │  │(Local FS)│ │ Graph  │ │Table (Cache)   │  │          ║
║  │  └──────────┘ └────────┘ └────────────────┘  │          ║
║  └───────────────────────────────────────────────┘          ║
║                                                              ║
║  ► INSERT TECHNICAL DEPLOYMENT DIAGRAM IMAGE HERE ◄         ║
╚══════════════════════════════════════════════════════════════╝
```

---

### 8.2 Inter-Service Communication

| Source | Destination | Protocol | Authentication |
|---|---|---|---|
| `chatbot.py` | Gemini API | HTTPS/REST | GEMINI_API_KEY |
| `chatbot.py` | Groq API | HTTPS/REST | GROQ_API_KEY |
| `chatbot.py` | Tavily API | HTTPS/REST | TAVILY_API_KEY (rotated) |
| `llm_formatter.py` | Databricks | HTTPS/REST | DATABRICKS_TOKEN |
| `graph_service.py` | Neo4j | Bolt/TLS | NEO4J_URI + credentials |
| `sentiment_service.py` | Exa AI | HTTPS/REST | EXA_API_KEY |
| `knowledge_base.py` | Databricks Spark | Spark SQL | DATABRICKS_TOKEN |

---

## 9. SYSTEM COMPONENTS

### 9.1 Input Service

**Purpose:** Receive and normalize raw user input before routing.

**Responsibilities:**
- Accept natural language text from terminal or REST endpoint
- Strip whitespace and normalize Unicode (particularly ₹ and other Indian currency symbols on Windows)
- Detect if input is a `quit`/`exit` command
- Pass normalized input to the query planner

**Inputs:** Raw string from terminal stdin or HTTP request body  
**Outputs:** Normalized query string  
**Dependencies:** Python `sys`, `os`, `.env` loader  
**Failure Cases:** Encoding errors on Windows (sys.stdout not UTF-8)  
**Recovery:** `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` is called at startup

---

### 9.2 OEM Resolver / Classifier

**Purpose:** Map free-text OEM mentions to canonical OEM identifiers.

**Responsibilities:**
- Maintain `KNOWN_OEMS` — list of 34 canonical OEM names
- Maintain `OEM_ALIASES` — dictionary mapping 80+ alias strings to canonical names
- Resolve user input ("tata", "DICV", "BharatBenz") to exact canonical name
- Fall back to substring matching when alias lookup fails

**Inputs:** Raw OEM name string from user query  
**Outputs:** Canonical OEM name string (e.g., `"DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD"`)  
**Dependencies:** `KNOWN_OEMS`, `OEM_ALIASES` constants  
**Failure Cases:** Unknown OEM not in registry  
**Recovery:** Returns `None`; LLM is informed that the OEM is unknown

---

### 9.3 Local Database (LocalDB)

**Purpose:** Primary fast-access structured product knowledge store.

**Responsibilities:**
- Load `Company_Product_Details_KG.json` at startup
- Index OEMs by canonical name and `oem_id`
- Resolve OEM lookups with alias + fuzzy substring matching
- Build rich text context blocks for LLM prompt injection
- Support product search by model name across all OEMs
- Support filtering by category, segment, or EV flag

**Inputs:** OEM name string, optional category/segment filter  
**Outputs:** Structured product dictionaries or formatted text context block  
**Dependencies:** `Company_Product_Details_KG.json` on local filesystem  
**Failure Cases:** File not found, JSON parse error  
**Recovery:** `_err()` logs structured JSON error; subsequent queries return empty results

---

### 9.4 Knowledge Base Cache

**Purpose:** Prevent redundant API calls by caching portfolio analysis results in a persistent Delta Table.

**Responsibilities:**
- Read cached subsections from `cv_d_service.fmaai.cir_knowledge_base` using company_name as primary key
- Write up to 6 rows per company using `MERGE ON (company_name + section + subsection)`
- Parse stored source citations back into structured dicts
- Determine cache validity based on `is_active = true` and latest `version`

**6-Row Cache Structure Per Company:**

| Row | Subsection | Content Type |
|---|---|---|
| 1 | DETAILED CATALOG | text (JSON string) |
| 2 | MORE DETAILS WEBSITE | text (URL) |
| 3 | NEW MODELS PLANNED WITH TENTATIVE DATE OF LAUNCH | text |
| 4 | CUSTOMER SENTIMENT ANALYSIS | structured (separate pipeline) |
| 5 | SEGMENT WISE COMPARATIVE ASSESSMENT WITH TMCV | text |
| 6 | SOURCES | text |

**Inputs:** Company name string  
**Outputs:** Dictionary with 6 subsection fields  
**Dependencies:** Apache Spark session, Databricks Delta Table  
**Failure Cases:** Spark session unavailable, Delta Table schema mismatch  
**Recovery:** Returns `None` on cache miss; triggers fresh generation pipeline

---

### 9.5 Graph Service

**Purpose:** Provide async Neo4j query execution with connection management and TTL caching.

**Key Classes:**
- `TTLQueryCache` — LRU cache with configurable TTL (default 300s) and max 256 entries
- `CachedResult` — Frozen dataclass storing `expires_at` and `rows`
- `GraphService` — Main service wrapping AsyncDriver

**Inputs:** Cypher query strings + parameters  
**Outputs:** List of result row dicts  
**Dependencies:** `neo4j` Python package, Neo4j database instance  
**Failure Cases:** Neo4j unavailable, query timeout, transient errors  
**Recovery:** `TransientError` triggers retry; persistent failure logs and propagates

---

### 9.6 Graph Sync Service

**Purpose:** Detect changes to source JSON files and trigger incremental Neo4j ingestion.

**Responsibilities:**
- Compute SHA-256 fingerprint of source JSON files
- Compare fingerprint against stored state in `graph_sync_state.json`
- Trigger ingestion only when content has changed
- Update state file with new fingerprint, timestamp, and product count
- Execute `RELATIONSHIP_REFRESH` Cypher to re-derive graph relationship properties

**Inputs:** Path to JSON source file, OEM name, brand name  
**Outputs:** `IngestionResult` or `None` (no change)  
**Failure Cases:** File not found, Cypher ingestion failure  
**Recovery:** State file not updated on failure; next run retries ingestion

---

### 9.7 Search Pipeline

**Purpose:** Execute multi-track web searches combining Tavily and DuckDuckGo.

**Three Search Tracks:**

| Track | Purpose | API | Credits |
|---|---|---|---|
| Track A | Product Catalog (name, price, GVW, payload) | Tavily Advanced | 2 |
| Track B | Upcoming New Models (launch dates) | Tavily Advanced | 2 |
| Track C | Segment Comparison vs. TMCV | Tavily Advanced | 2 |
| Enrichment | Supplemental content | DuckDuckGo | 0 |

**Key Mechanisms:**
- Global URL deduplication via `threading.Lock()` — no URL appears in two tracks
- DuckDuckGo timeout: 10s per request, 15s per future, 30s total wall-clock cap
- `source_quality_score()` ranks results by domain authority
- `ThreadPoolExecutor` with max 3 workers for concurrent DDG searches

---

### 9.8 LLM Formatter

**Purpose:** Use Claude (via Databricks Foundation Model API) to convert raw search context into structured subsection content.

**Three Formatting Functions:**

| Function | Output |
|---|---|
| `format_detailed_catalog()` | JSON product catalog table (Sub 1) |
| `format_upcoming_models()` | Bullet list with citations (Sub 3) |
| `format_segment_comparison()` | Segment-wise SWOT table vs. TMCV (Sub 5) |

---

### 9.9 Validation Service

**Purpose:** Enforce data quality constraints on extracted product facts.

**Verification Statuses:**

| Status | Condition |
|---|---|
| `VERIFIED` | evidence_weight ≥ 80 AND all checks pass |
| `PARTIAL` | evidence_weight 1–79 AND all checks pass |
| `REJECT` | Value == "REJECT" OR source mismatch OR not plausible |

---

### 9.10 Verification Service

**Purpose:** Score product data completeness and deduplicate near-identical products.

**Confidence Scoring:**

| Field Present | Points |
|---|---|
| name | 20 |
| payload | 15 |
| GVW | 15 |
| price | 10 |
| application | 10 |
| Source Rank 1 (OEM site) | 30 |
| Source Rank 2 (Major portal) | 20 |
| Source Rank 3 (Other) | 10 |
| **Maximum** | **100** |

---

### 9.11 Comparative Engine

**Purpose:** Generate segment-wise competitive assessment of any OEM vs. Tata Motors CV.

Segments analysed: `SCV, LCV, ICV, MCV, HCV, BUS, EV`

**Output per Segment:**
```json
{
  "segment": "HCV",
  "strengths": ["Aggressive pricing in 49T GVW segment"],
  "weaknesses": ["Smaller dealer network vs TMCV"],
  "market_position": "Price challenger",
  "recommendation": "Strengthen after-sales in Tier-2 cities",
  "segment_competitiveness_score": 62
}
```

---

### 9.12 Recommendation Engine

**Purpose:** Generate strategic portfolio-level recommendations based on gap analysis.

**Portfolio Breadth Score:**

```
portfolio_breadth_score = (covered_segments / total_segments) × 100
```

---

### 9.13 Sentiment Service

**Purpose:** Aggregate and analyze public sentiment from multiple web sources.

**Data Sources:**
- **Tavily** — News articles and reviews (basic search, 5 results)
- **Reddit** — Community discussions and owner experiences
- **Exa AI** — Semantic search for vehicle review content

---

## 10. AGENT ARCHITECTURE

### 10.1 Architecture Classification

This project implements a **Multi-Agent Architecture** where specialized agents collaborate through a shared orchestration pipeline coordinated by `product_portfolio_agent.py`.

> **Note for Future Maintainers:** The architecture is designed to be migrated to LangGraph or CrewAI with minimal refactoring, as each agent already has clearly defined input/output contracts.

---

### 10.2 Agent 1 — Query Planner Agent

**Purpose:** Determine the type of query and route it to the appropriate data pipeline.

**Inputs:** Normalized user query string  
**Outputs:** Route decision, target OEM list, segment hint  
**Tools:** OEM Resolver, KNOWN_OEMS registry  
**Failure Handling:** If OEM not recognized → return helpful error message listing known OEMs

---

### 10.3 Agent 2 — Research Agent (Portfolio Agent)

**Purpose:** Execute the full 6-subsection product portfolio report for a given OEM.

**Pipeline (per company):**
```
1. KB Cache Check         → [HIT] return cached data
                            [MISS] proceed to step 2
2. Track A: Catalog       → Tavily product specs search
3. Track B: New Models    → Tavily upcoming models search
4. Track C: Comparison    → Tavily segment vs TMCV search
5. DDG Enrichment         → Supplemental content for all tracks
6. LLM Format Sub 1       → Detailed Catalog (JSON)
7. LLM Format Sub 3       → New Models text
8. LLM Format Sub 5       → Segment Comparison text
9. Assemble Subsections   → Sub 2 (website), Sub 4 (pre-existing), Sub 6 (sources)
10. KB Cache Write        → MERGE upsert 6 rows
```

**Inputs:** Company name string  
**Outputs:** `ProductPortfolioResult` dataclass with 6 subsection fields + `success` flag  
**Tools:** `search_pipeline`, `knowledge_base`, `llm_formatter`, `TavilyClient`, `DDGS`

---

### 10.4 Agent 3 — Knowledge Graph Agent

**Purpose:** Answer relationship-rich queries by traversing the Neo4j knowledge graph.

**Inputs:** Cypher query or natural language query requiring graph traversal  
**Outputs:** List of node/relationship result dicts  
**Tools:** `GraphService`, `TTLQueryCache`  
**Failure Handling:** Returns empty list if Neo4j unavailable

---

### 10.5 Agent 4 — Retrieval Agent

**Purpose:** Retrieve relevant product context from local storage and web for LLM consumption.

**Inputs:** OEM name, query type  
**Outputs:** Combined context string for LLM injection  
**Tools:** `LocalDB`, `TavilyClient`, `DDGS`  
**Failure Handling:** Web search failure does not block response; local context always available

---

### 10.6 Agent 5 — Validation Agent

**Purpose:** Enforce factual quality constraints on all extracted product data.

**Inputs:** `list[ExtractedProduct]`  
**Outputs:** Filtered, tagged `list[ExtractedProduct]`  
**Tools:** `MenuCleanerAgent`, `ProductValidatorAgent`, OEM domain registry  
**Failure Handling:** Unverifiable products are marked REJECTED, not silently dropped

---

### 10.7 Agent 6 — Comparative Analysis Agent

**Purpose:** Generate SWOT analysis for any OEM across all 7 vehicle segments vs. TMCV benchmark.

**Inputs:** Company name, list of company products  
**Outputs:** List of per-segment comparison dicts  
**Tools:** Gemini REST API, `TATA_MOTORS_CV.json` benchmark  
**Failure Handling:** Gemini failure → empty strengths/weaknesses with score=0 returned

---

### 10.8 Agent 7 — Recommendation Agent

**Purpose:** Generate strategic portfolio recommendations based on gap analysis.

**Inputs:** Company name, segment comparisons, catalog  
**Outputs:** Portfolio recommendation dict with covered/missing/weak segments  
**Tools:** Gemini REST API  
**Failure Handling:** Returns empty recommendations if Gemini fails

---

### 10.9 Agent 8 — Sentiment Agent

**Purpose:** Aggregate and analyze public sentiment about an OEM and its products.

**Inputs:** OEM name, specific product name (optional)  
**Outputs:** Sentiment summary text stored in KB Sub 4  
**Tools:** Tavily API, Reddit, Exa API, Gemini REST API  
**Failure Handling:** Missing API key → empty snippet list for that source

---

### 10.10 Agent 9 — Formatter Agent

**Purpose:** Transform raw search results into polished, citation-backed structured content.

**Inputs:** List of search result dicts, company name, subsection type  
**Outputs:** Formatted text string with citations  
**Tools:** `openai.OpenAI` client (Databricks endpoint), Claude model  
**Failure Handling:** Exception caught per subsection; empty string returned

---

### 10.11 Agent 10 — Verification Agent

**Purpose:** Score and deduplicate product records before storage.

**Inputs:** List of product dicts  
**Outputs:** Deduplicated list with confidence scores  
**Tools:** `python-Levenshtein`  
**Failure Handling:** Import error at startup → no deduplication applied

---

## 11. MULTI-AGENT TOPOLOGY

### 11.1 Topology Diagram Placeholder

```text
╔══════════════════════════════════════════════════════════════════╗
║              [MULTI-AGENT TOPOLOGY DIAGRAM]                      ║
║                                                                  ║
║  User Query                                                      ║
║       │                                                          ║
║       ▼                                                          ║
║  ┌────────────────────────┐                                      ║
║  │   Query Planner Agent  │ ◄── OEM Resolver                    ║
║  └─────────┬──────────────┘                                      ║
║            │                                                     ║
║    ┌───────┼────────────────────────┐                           ║
║    │       │                        │                            ║
║    ▼       ▼                        ▼                            ║
║ ┌──────────────┐  ┌───────────────┐ ┌──────────────────────┐   ║
║ │Retrieval     │  │ Research      │ │ Knowledge Graph       │   ║
║ │Agent         │  │ Agent         │ │ Agent                 │   ║
║ │(LocalDB+Web) │  │ (Portfolio)   │ │ (Neo4j)               │   ║
║ └──────┬───────┘  └───────┬───────┘ └───────────┬──────────┘   ║
║        │                  │                      │              ║
║        │         ┌────────┴───────────┐          │              ║
║        │         │                   │           │              ║
║        │    ┌────▼──────┐  ┌─────────▼────┐     │              ║
║        │    │Comparative│  │Recommendation│     │              ║
║        │    │Agent      │  │Agent         │     │              ║
║        │    └────┬──────┘  └─────────┬────┘     │              ║
║        └─────────┼───────────────────┼───────────┘              ║
║                  ▼                   │                           ║
║        ┌─────────────────┐           │                          ║
║        │ Validation      │           │                          ║
║        │ Agent           │           │                          ║
║        └────────┬────────┘           │                          ║
║                 │                    │                           ║
║                 ▼                    ▼                           ║
║        ┌───────────────────────────────────────┐                ║
║        │         Formatter Agent               │                ║
║        │   (LLM Formatter / LLMClient)         │                ║
║        └───────────────────┬───────────────────┘                ║
║                            ▼                                     ║
║                    Final Response / Report                       ║
║                                                                  ║
║  ► INSERT MULTI-AGENT TOPOLOGY DIAGRAM IMAGE HERE ◄             ║
╚══════════════════════════════════════════════════════════════════╝
```

---

### 11.2 Agent Directory

| Agent | Role | Inputs | Outputs | Tools | Dependencies | Escalation |
|---|---|---|---|---|---|---|
| Query Planner | Route queries | User query | Route + OEM list | OEM Resolver | KNOWN_OEMS, OEM_ALIASES | Terminal error message |
| Research Agent | Portfolio report | Company name | ProductPortfolioResult | Tavily, DDG, KB, LLM | search_pipeline, knowledge_base | Cache miss → full pipeline |
| Knowledge Graph | Graph traversal | Cypher query | Result rows | Neo4j | graph_service, graph_sync | Neo4j down → empty result |
| Retrieval Agent | Context building | OEM name | Context string | LocalDB, Tavily | JSON KG, Tavily API | No web → local-only context |
| Validation Agent | Data quality | ExtractedProduct list | Tagged product list | MenuCleaner, Validator | OEM registry | Unverifiable → REJECTED |
| Comparative Agent | SWOT analysis | Company, products | Segment comparisons | Gemini REST | TATA_MOTORS_CV.json | API fail → empty scores |
| Recommendation Agent | Gap analysis | Company, comparisons | Recommendations | Gemini REST | Comparative results | API fail → empty text |
| Sentiment Agent | Sentiment | OEM name | Sentiment text | Tavily, Exa, Gemini | API keys | Missing key → skip source |
| Formatter Agent | Structured output | Search results | Formatted text | Claude (Databricks) | LLM_MODEL, DATABRICKS_TOKEN | Fail → empty subsection |
| Verification Agent | Deduplication | Product list | Deduplicated list | Levenshtein | python-Levenshtein | Import error → no dedup |

---

## 12. END-TO-END DATA FLOW

### 12.1 Data Flow Diagram Placeholder

```text
╔══════════════════════════════════════════════════════════════╗
║              [END-TO-END DATA FLOW DIAGRAM]                  ║
║                                                              ║
║  External World                                              ║
║  ┌──────────────────────────────────────────────────┐       ║
║  │ OEM Websites → Brochures → PDFs → Web Content   │       ║
║  └────────────────────────┬─────────────────────────┘       ║
║                           │ (Tavily/DDG crawl at query time) ║
║                           ▼                                  ║
║  ┌──────────────────────────────────────────────────┐       ║
║  │           SEARCH PIPELINE                        │       ║
║  │  Track A: Catalog | Track B: New Models          │       ║
║  │  Track C: Comparison | Enrichment: DDG           │       ║
║  └────────────────────────┬─────────────────────────┘       ║
║                           ▼                                  ║
║  ┌──────────────────────────────────────────────────┐       ║
║  │          LLM FORMATTER (Claude/Gemini)           │       ║
║  │  Search Context → Structured Subsections         │       ║
║  └────────────────────────┬─────────────────────────┘       ║
║             ┌─────────────┼───────────────┐                 ║
║             ▼             ▼               ▼                  ║
║         ┌───────┐    ┌────────┐    ┌────────────┐           ║
║         │ JSON  │    │ Neo4j  │    │ Delta Table│           ║
║         │  KG   │    │ Graph  │    │ KB Cache   │           ║
║         └───┬───┘    └────┬───┘    └─────┬──────┘           ║
║             └─────────────┼──────────────┘                  ║
║                           ▼                                  ║
║  ┌──────────────────────────────────────────────────┐       ║
║  │           LLM REASONING LAYER                    │       ║
║  │  Gemini 2.0 Flash → Groq LLaMA fallback         │       ║
║  └────────────────────────┬─────────────────────────┘       ║
║                           ▼                                  ║
║  ┌──────────────────────────────────────────────────┐       ║
║  │           VALIDATION + VERIFICATION              │       ║
║  └────────────────────────┬─────────────────────────┘       ║
║                           ▼                                  ║
║  ┌──────────────────────────────────────────────────┐       ║
║  │           FINAL RESPONSE                         │       ║
║  │   Terminal / REST JSON / DOCX Report             │       ║
║  └──────────────────────────────────────────────────┘       ║
║                                                              ║
║  ► INSERT END-TO-END DATA FLOW DIAGRAM IMAGE HERE ◄         ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 13. QUERY PROCESSING FLOW

### 13.1 Step-by-Step Query Execution

**Step 1 — User Input Received**  
User types a natural language question in the terminal or sends a POST request. Input is sanitized and `quit`/`exit` triggers session termination.

**Step 2 — OEM Resolution**  
`LocalDB.resolve_oem(query)` scans the query for OEM name mentions. Alias table maps shorthand to canonical name; substring fallback used if exact alias not found.

**Step 3 — Context Building from Local DB**  
`LocalDB.build_context_for_oem(oem_name)` retrieves all products for the OEM (up to 20) and builds a detailed text block with all available fields: commercial, weight, engine, EV specs, dimensions, performance, cabin, passengers, maintenance, dealer, market, financial, regulatory.

**Step 4 — Live Web Enrichment (if needed)**  
`WebSearcher.search()` calls Tavily Advanced search with key rotation across 5 API keys. Results formatted as numbered context blocks with URLs.

**Step 5 — Context Injection**  
Combined local + web context is injected: `CONTEXT FROM LOCAL DB AND WEB SEARCH: {context}\n\nUSER QUESTION: {query}`

**Step 6 — LLM Reasoning**  
`LLMClient.chat()` tries Gemini 2.0 Flash (up to 3 retries with exponential backoff). On daily quota exhaustion switches to Groq LLaMA-3.3-70B.

**Step 7 — Conversation History Management**  
Successful turns appended to `_history` (last 6 turns used). Enables follow-up queries.

**Step 8 — Response Delivery**  
LLM response is printed to terminal / returned as JSON from REST endpoint.

---

### 13.2 Query Processing Flow Diagram Placeholder

```text
╔══════════════════════════════════════════════════════════════╗
║              [QUERY EXECUTION FLOW DIAGRAM]                  ║
║                                                              ║
║  User Input                                                  ║
║       │                                                      ║
║       ▼                                                      ║
║  ┌──────────────────┐                                       ║
║  │ Input Sanitizer  │  Strip whitespace, check quit/exit    ║
║  └────────┬─────────┘                                       ║
║           ▼                                                  ║
║  ┌──────────────────┐                                       ║
║  │  OEM Resolver    │  OEM_ALIASES + KNOWN_OEMS lookup      ║
║  └────────┬─────────┘                                       ║
║    ┌──────┴───────────────────┐                             ║
║    │                          │                              ║
║    ▼                          ▼                              ║
║ [OEM Found]              [OEM Unknown]                       ║
║    │                          │                              ║
║    ▼                          ▼                              ║
║ Build Local Context    Return Error Message                  ║
║    │                                                         ║
║    ▼                                                         ║
║ Web Enrichment (Tavily)                                      ║
║    │                                                         ║
║    ▼                                                         ║
║ Inject Context + Query → LLM Client                         ║
║    │                                                         ║
║    ├── Gemini 2.0 Flash ──► [OK] → Response                 ║
║    │                        [429] → Retry with backoff      ║
║    │                        [Quota] → Switch to Groq        ║
║    │                                                         ║
║    └── Groq LLaMA-3.3-70B ──► [OK] → Response              ║
║                                [Fail] → Error JSON          ║
║           ▼                                                  ║
║  Update Conversation History                                ║
║           ▼                                                  ║
║  Deliver Response to User                                   ║
║                                                              ║
║  ► INSERT QUERY EXECUTION FLOW DIAGRAM IMAGE HERE ◄         ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 14. KNOWLEDGE GRAPH ARCHITECTURE

### 14.1 Graph Model

**Node Types:**

| Node Label | Properties | Description |
|---|---|---|
| `OEM` | name, country, founded, website, ownership | The manufacturing organization |
| `Brand` | name | Sub-brand under an OEM (e.g., BharatBenz under Daimler) |
| `Product` | name, segment, payload, GVW, fuel_type, price, status, technology_profile, segment_profile | Individual vehicle model |
| `MarketSegment` | name | SCV, LCV, ICV, MCV, HCV, BUS, EV |
| `Technology` | name | LFP battery, CNG, Diesel, Electric Motor, etc. |
| `Regulation` | name, norm | BS6, BS6 Phase II, AIS140, etc. |

**Relationship Types:**

| Relationship | From → To | Properties |
|---|---|---|
| `MANUFACTURES` | OEM → Product | since |
| `BELONGS_TO_BRAND` | Product → Brand | |
| `PRODUCT_TARGETS_SEGMENT` | Product → MarketSegment | primary |
| `PRODUCT_USES_TECHNOLOGY` | Product → Technology | |
| `COMPLIES_WITH` | Product → Regulation | certified_date |
| `COMPETES_WITH` | Product → Product | segment, competitiveness_score |
| `SUBSIDIARY_OF` | OEM → OEM | since |

---

### 14.2 Cypher Examples

**Find all OEMs with EV products in HCV segment:**
```cypher
MATCH (o:OEM)-[:MANUFACTURES]->(p:Product)
      -[:PRODUCT_TARGETS_SEGMENT]->(s:MarketSegment {name: "HCV"})
WHERE EXISTS((p)-[:PRODUCT_USES_TECHNOLOGY]->(:Technology {name: "Electric"}))
RETURN o.name, p.name, p.payload
ORDER BY p.payload DESC
```

**Find products competing with Tata Prima:**
```cypher
MATCH (p:Product {name: "Tata Prima"})-[:COMPETES_WITH]->(rival:Product)
MATCH (o:OEM)-[:MANUFACTURES]->(rival)
RETURN o.name, rival.name, rival.payload, rival.price
```

---

### 14.3 Graph Synchronization

1. SHA-256 fingerprint computed for source JSON file  
2. Fingerprint compared against `graph_sync_state.json`  
3. If changed: `GraphIngestionService.ingest_json()` is called  
4. State file updated with new fingerprint, timestamp, and product count  
5. `RELATIONSHIP_REFRESH` Cypher re-derives `technology_profile` and `segment_profile`

---

### 14.4 Neo4j Graph Diagram Placeholder

```text
╔══════════════════════════════════════════════════════════════╗
║              [NEO4J KNOWLEDGE GRAPH DIAGRAM]                 ║
║                                                              ║
║   (OEM: Ashok Leyland)                                       ║
║          │ MANUFACTURES                                      ║
║          ▼                                                   ║
║   (Product: U-Truck 3118)                                    ║
║          │                   │                               ║
║          │ TARGETS_SEGMENT   │ USES_TECHNOLOGY               ║
║          ▼                   ▼                               ║
║   (Segment: HCV)      (Technology: CNG)                      ║
║                                                              ║
║   (Product: U-Truck 3118)                                    ║
║          │ COMPETES_WITH                                     ║
║          ▼                                                   ║
║   (Product: Tata SIGNA 3118.T)                               ║
║          │ MANUFACTURED_BY                                   ║
║          ▼                                                   ║
║   (OEM: Tata Motors CV)                                      ║
║                                                              ║
║  ► INSERT NEO4J GRAPH DIAGRAM IMAGE HERE ◄                  ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 15. RAG ARCHITECTURE

### 15.1 RAG Pipeline Overview

| Step | Component | Description |
|---|---|---|
| 1. Document Store | `Company_Product_Details_KG.json` | Pre-indexed structured product data |
| 2. Query Understanding | OEM Resolver | Extract OEM + segment intent from query |
| 3. Retrieval | `LocalDB.build_context_for_oem()` | Fetch all product data for target OEM |
| 4. Web Augmentation | `WebSearcher.search()` | Tavily live results for freshness |
| 5. Context Window Assembly | `LLMClient.chat()` | Inject retrieved context into LLM prompt |
| 6. LLM Generation | Gemini 2.0 Flash / Groq | Synthesize answer from grounded context |
| 7. Citation Extraction | `_build_citation_list()` | Extract source URLs from search results |
| 8. Validation | `FactValidator` | Verify facts against source domains |
| 9. Output | Terminal / REST Response | Grounded, cited answer |

---

### 15.2 RAG Architecture Diagram Placeholder

```text
╔══════════════════════════════════════════════════════════════╗
║              [RAG ARCHITECTURE DIAGRAM]                      ║
║                                                              ║
║  User Query                                                  ║
║       │                                                      ║
║       ▼                                                      ║
║  ┌─────────────────────────────┐                            ║
║  │  Query Understanding        │                            ║
║  │  OEM Resolver + Seg Detect  │                            ║
║  └────────────┬────────────────┘                            ║
║    ┌──────────┴───────────────┐                             ║
║    │                          │                              ║
║    ▼                          ▼                              ║
║ ┌──────────────────┐  ┌──────────────────┐                 ║
║ │ Local JSON KG    │  │  Tavily Web      │                 ║
║ │ Retrieval        │  │  Search          │                 ║
║ │ (OEM products)   │  │  (live results)  │                 ║
║ └─────────┬────────┘  └───────┬──────────┘                 ║
║           └─────────┬─────────┘                             ║
║                     ▼                                        ║
║  ┌───────────────────────────────────────┐                  ║
║  │     CONTEXT ASSEMBLY                  │                  ║
║  │  Local context + Web snippets         │                  ║
║  │  Injected into LLM prompt             │                  ║
║  └───────────────────┬───────────────────┘                  ║
║                      ▼                                       ║
║  ┌───────────────────────────────────────┐                  ║
║  │     LLM GENERATION                    │                  ║
║  │  Gemini 2.0 Flash / Groq LLaMA       │                  ║
║  └───────────────────┬───────────────────┘                  ║
║                      ▼                                       ║
║  ┌───────────────────────────────────────┐                  ║
║  │     VALIDATION + CITATIONS            │                  ║
║  │  FactValidator + source URL list      │                  ║
║  └───────────────────┬───────────────────┘                  ║
║                      ▼                                       ║
║           Cited, Grounded Response                          ║
║                                                              ║
║  ► INSERT RAG ARCHITECTURE DIAGRAM IMAGE HERE ◄             ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 16. DATA COLLECTION PIPELINE

### 16.1 Pipeline Steps

| Step | Activity | Tool / Method |
|---|---|---|
| 1 | OEM Discovery | Canonical 34-OEM registry in `chatbot.py` / `config.py` |
| 2 | Website Identification | `company_websites.json` static map of OEM → URL |
| 3 | Web Crawling | Tavily Advanced Search targeting OEM official websites |
| 4 | Brochure Extraction | Tavily PDF link detection in search results |
| 5 | Content Parsing | LLM extraction from raw Tavily/DDG content |
| 6 | Metadata Tagging | LLM assigns category, segment, fuel type |
| 7 | Data Structuring | JSON schema conformance per product record |
| 8 | Validation | FactValidator + VerificationAgent scoring |
| 9 | JSON Storage | Written to `Company_Product_Details_KG.json` |
| 10 | Neo4j Ingestion | `GraphSyncService.sync_json_if_changed()` |
| 11 | SQLite Storage | Embedding vectors and metadata indexes |
| 12 | KB Cache Write | `_cache_to_knowledge_base()` for all 6 subsections |

---

### 16.2 Data Collection Pipeline Diagram Placeholder

```text
╔══════════════════════════════════════════════════════════════╗
║          [DATA COLLECTION PIPELINE DIAGRAM]                  ║
║                                                              ║
║  OEM Registry (34 companies)                                 ║
║         │                                                    ║
║         ▼                                                    ║
║  company_websites.json (static URL map)                      ║
║         │                                                    ║
║         ▼                                                    ║
║  Tavily Web Crawl (Track A: Catalog)                         ║
║         │                                                    ║
║         ├── Brochure PDFs → LLM Extraction                   ║
║         └── Website Content → LLM Parsing                    ║
║                  │                                           ║
║                  ▼                                           ║
║  DuckDuckGo Enrichment (supplemental content)                ║
║                  │                                           ║
║                  ▼                                           ║
║  LLM Formatter (Claude) → Structured JSON                    ║
║                  │                                           ║
║                  ▼                                           ║
║  FactValidator + VerificationAgent                           ║
║                  │                                           ║
║     ┌────────────┼──────────────┬──────────────┐            ║
║     │            │              │              │             ║
║     ▼            ▼              ▼              ▼             ║
║  JSON KG      Neo4j          SQLite        Delta Table       ║
║ (filesystem)  (Graph)       (Embeddings)   (KB Cache)        ║
║                                                              ║
║  ► INSERT DATA COLLECTION PIPELINE DIAGRAM IMAGE HERE ◄     ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 17. MEMORY ARCHITECTURE

### 17.1 Short-Term Memory (Conversation History)

Managed by `LLMClient._history` (in-memory list):

| Property | Value |
|---|---|
| Format | `[{"role": "user"|"model", "content": str}]` |
| Capacity | Last 6 turns used for context |
| Scope | Single session (lost on restart) |
| Reset Command | `reset` in terminal |

---

### 17.2 Long-Term Memory (Knowledge Base Cache)

Managed by `knowledge_base.py` via Databricks Delta Table:

| Property | Value |
|---|---|
| Table | `cv_d_service.fmaai.cir_knowledge_base` |
| Primary Key | `company_name` (case-insensitive UPPER match) |
| Retention | Active records retained indefinitely |
| Versioning | Queries read `ORDER BY version DESC, updated_at DESC` |
| Update Frequency | Monthly by default |

---

### 17.3 Graph Memory (Neo4j)

The Neo4j graph serves as a **long-term relational memory** for product relationships:

- Persistent across sessions
- Updated incrementally via `GraphSyncService`
- 5-minute in-memory TTL cache for hot queries

---

### 17.4 Local File Memory

| File | Purpose |
|---|---|
| `Company_Product_Details_KG.json` | Primary product knowledge store (loaded at startup) |
| `graph_sync_state.json` | Fingerprint + timestamp state per synchronized source file |

---

## 18. DATABASE ARCHITECTURE

### 18.1 Database Topology Diagram Placeholder

```text
╔══════════════════════════════════════════════════════════════╗
║              [DATABASE ARCHITECTURE DIAGRAM]                 ║
║                                                              ║
║  ┌───────────────────────────────────────────────────────┐  ║
║  │                   APPLICATION LAYER                   │  ║
║  └─────────┬──────────┬────────────┬──────────┬──────────┘  ║
║            │          │            │          │              ║
║            ▼          ▼            ▼          ▼              ║
║       ┌─────────┐ ┌────────┐ ┌─────────┐ ┌──────────────┐  ║
║       │  JSON   │ │ Neo4j  │ │ SQLite  │ │Delta Table   │  ║
║       │  KG     │ │ Graph  │ │(local)  │ │(Databricks)  │  ║
║       │Local FS │ │Bolt URI│ │Embedded │ │Spark SQL     │  ║
║       └─────────┘ └────────┘ └─────────┘ └──────────────┘  ║
║                                                              ║
║  Data Type:                                                  ║
║  JSON KG   → Structured product records (batch loaded)       ║
║  Neo4j     → Entity relationships (graph traversal)          ║
║  SQLite    → Local embeddings + metadata indexes             ║
║  Delta     → Portfolio KB cache (ACID, versioned)            ║
║                                                              ║
║  ► INSERT DATABASE ARCHITECTURE DIAGRAM IMAGE HERE ◄        ║
╚══════════════════════════════════════════════════════════════╝
```

---

### 18.2 Synchronization Rules

| Source | Target | Trigger | Method |
|---|---|---|---|
| JSON KG | Neo4j | File SHA-256 change | `GraphSyncService.sync_json_if_changed()` |
| Web Search | Delta Table KB | KB cache miss | `_cache_to_knowledge_base()` |
| Delta Table KB | Application | Query time | `_check_knowledge_base()` |
| JSON KG | LLMClient | Startup | `LocalDB._load()` |

---

### 18.3 Caching Strategy

| Layer | Type | TTL | Eviction |
|---|---|---|---|
| `TTLQueryCache` (Neo4j) | In-memory LRU | 300 seconds | LRU + TTL expiry |
| Delta Table KB | Persistent | Monthly | `is_active = false` + new version write |
| JSON KG (LocalDB) | In-memory at startup | Session lifetime | Process restart |
| DDG URL dedup set | In-memory per session | Per search session | `_reset_seen_urls()` |

---

### 18.4 Backup Strategy

| Database | Backup Method | Frequency |
|---|---|---|
| JSON KG | Git version control + manual snapshot | On every data update |
| Neo4j | Neo4j Admin backup (online backup) | Weekly |
| SQLite | File copy to backup volume | Daily |
| Delta Table KB | Databricks Delta time travel (30-day retention) | Automatic |

---

## 19. NEO4J ARCHITECTURE

### 19.1 Connection Management

| Property | Value |
|---|---|
| Driver | `AsyncGraphDatabase.driver()` (async, bolt+s or neo4j+s) |
| Config | `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD` |
| Database | Configurable (default `neo4j`) |
| Connection Pool | Default max 100 connections (Neo4j driver managed) |
| Health Check | `verify_connectivity()` on connect |

---

### 19.2 Query Execution Modes

| Mode | Method | Use Case |
|---|---|---|
| Read (cached) | `execute_read()` via session | Product lookups, relationship traversals |
| Write | `execute_write()` via session | Relationship refresh, property updates |

---

### 19.3 Error Handling

| Exception | Handling |
|---|---|
| `ServiceUnavailable` | Log + raise `GraphConfigurationError` |
| `TransientError` | Retry (Neo4j driver built-in retry) |
| `SessionExpired` | Re-connect and retry |
| `Neo4jError` | Log + propagate |

---

### 19.4 Relationship Refresh Cypher

```cypher
MATCH (p:Product)
OPTIONAL MATCH (p)-[:PRODUCT_USES_TECHNOLOGY]->(t:Technology)
OPTIONAL MATCH (p)-[:PRODUCT_TARGETS_SEGMENT]->(s:MarketSegment)
WITH p,
     collect(DISTINCT t.name) AS tech,
     collect(DISTINCT s.name) AS segments
SET  p.relationship_refreshed_at = datetime(),
     p.technology_profile        = tech,
     p.segment_profile           = segments
```

---

## 20. SQLITE ARCHITECTURE

### 20.1 Purpose

SQLite serves as a local embedded database for:

- **Embedding Storage:** Vector embeddings for product descriptions (future activation)
- **Metadata Indexes:** Fast local lookups for product IDs, OEM mappings
- **Session Logs:** Optional logging of query-response pairs for analytics

**Location:** `chatbot_module/database/sqlite/`  
**Configuration:** `SQLITE_DB_PATH` environment variable

---

### 20.2 Planned Schema

```sql
CREATE TABLE products (
    id          TEXT PRIMARY KEY,
    oem_name    TEXT NOT NULL,
    model_name  TEXT NOT NULL,
    segment     TEXT,
    payload     TEXT,
    gvw         TEXT,
    fuel_type   TEXT,
    embedding   BLOB,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE query_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  TEXT,
    query       TEXT,
    oem_name    TEXT,
    response    TEXT,
    tokens_used INTEGER,
    latency_ms  INTEGER,
    timestamp   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 21. VECTOR DATABASE ARCHITECTURE

### 21.1 Current State

The vector database pipeline is architecturally planned but not yet activated:

- `EMBEDDING_MODEL` environment variable defined in `.env.example`
- `database/sqlite/` directory exists for local vector storage
- `requirements.txt` includes `langchain` (vector store abstractions)

---

### 21.2 Planned Vector Architecture

**Embedding Pipeline:**
1. Product description + specifications concatenated into a text chunk
2. Text chunk passed to the embedding model (e.g., `text-embedding-004`)
3. 768 or 1536-dimensional vector stored in SQLite `embedding` column
4. OEM name, segment, product ID stored as metadata

**Retrieval:**
- Query text is embedded using the same model
- Cosine similarity search across all product embeddings
- Top-K results returned for LLM context injection

**Use Case Examples:**
- "Find all trucks with range over 500km" → semantic embedding matches range-related products
- "Which OEMs have refrigerated cargo vehicles?" → embedding matches application descriptions

---

## 22. WORKFLOW & ORCHESTRATION

### 22.1 Current Orchestration Model

The system uses **custom Python orchestration** via `product_portfolio_agent.py`:

1. **Sequential subsection generation** — Sub 1, 3, 5 generated in order
2. **Cache-first strategy** — KB cache checked before any expensive API call
3. **Fail-soft subsections** — each subsection failure is isolated; others continue
4. **Batch refresh support** — `batch_refresh_all_portfolios(companies)` loops through multiple OEMs

---

### 22.2 LangGraph Integration (Planned)

| LangGraph Concept | Current Equivalent |
|---|---|
| `node` | Each agent function |
| `edge` | Python function call |
| `conditional_edge` | `if kb_cache_hit: return` |
| `state` | `ProductPortfolioResult` dataclass |
| `graph.compile()` | `product_portfolio_agent.generate_product_portfolio()` |

---

### 22.3 Retry & Failure Handling

| Failure Mode | Recovery Strategy |
|---|---|
| Gemini 429 (rate limit) | Wait `retry_after` seconds, retry up to 3 times |
| Gemini daily quota | Permanently switch to Groq for current session |
| Groq 429 (rate limit) | Wait, retry up to 3 times |
| Tavily key exhausted | Rotate to next key in `_KEYS` list |
| DDG timeout | Skip DDG; proceed with Tavily-only context |
| Neo4j unavailable | Return empty graph results; chatbot continues |
| KB cache unavailable | Proceed to fresh generation pipeline |
| LLM formatter failure | Return empty string for subsection |

---

## 23. TOOLS & INTEGRATIONS

### 23.1 External API Integrations

| Tool | Purpose | Auth Method | Rate Limits |
|---|---|---|---|
| **Tavily API** | Advanced web search with answer synthesis | `TAVILY_API_KEY` (5 keys rotated) | ~2 credits/advanced call |
| **DuckDuckGo DDGS** | Free supplemental web search | None (anonymous) | Soft rate limits; max 3 workers |
| **Google Gemini 2.0 Flash** | Primary conversational LLM | `GEMINI_API_KEY` | Per-minute + per-day quotas |
| **Groq LLaMA-3.3-70B** | Fallback LLM on Gemini quota exhaustion | `GROQ_API_KEY` | Per-minute tokens |
| **Gemini 1.5 Flash REST** | Comparative + Recommendation engines | `GEMINI_API_KEY` | Per-minute quotas |
| **Databricks Claude** | Batch LLM formatting | `DATABRICKS_TOKEN` + `DATABRICKS_HOST` | Workspace quotas |
| **Exa AI** | Semantic web search for sentiment | `EXA_API_KEY` | Per-call credits |
| **Neo4j** | Knowledge graph storage and traversal | `NEO4J_URI` + credentials | Connection pool (100) |

---

### 23.2 Internal Tools

| Tool | Location | Purpose |
|---|---|---|
| `LocalDB` | `chatbot.py` | In-memory JSON product index |
| `TTLQueryCache` | `graph_service.py` | Neo4j result cache |
| `GraphSyncService` | `graph_sync.py` | Incremental graph ingestion |
| `FactValidator` | `validation.py` | Product fact quality enforcement |
| `VerificationAgent` | `verification.py` | Confidence scoring + deduplication |
| `tavily_limiter` | `config.py` | Token bucket rate limiter for Tavily |

---

## 24. AGENT SPECIFICATIONS

### 24.1 ProductPortfolioResult Dataclass

```python
@dataclass
class ProductPortfolioResult:
    success: bool
    company_name: str
    detailed_catalog: str | None          # Sub 1: JSON catalog
    more_details_website: str | None      # Sub 2: URL text
    upcoming_new_models: str | None       # Sub 3: new launches
    customer_sentiment: str | None        # Sub 4: pre-existing
    segment_comparison: str | None        # Sub 5: SWOT vs TMCV
    sources_text: str | None              # Sub 6: citations
    error_message: str | None            # error if success=False
```

---

### 24.2 System Prompt (LLM Persona)

```
You are an expert commercial vehicle (CV) industry analyst and product specialist.
You have deep knowledge about the following 34 OEMs:
ALTIGREEN, ARRIVAL, ASHOK LEYLAND LIMITED, ASHWA MOBILITY, ATUL AUTO,
BLUE ENERGY MOTORS, DAF TRUCKS, DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD,
EINRIDE, EKA MOBILITY, EULER MOTORS PVT LTD, FORCE MOTORS LIMITED,
GREENPOWER MOTOR, ISUZU INDIA, JBM AUTO LIMITED, KINETIC GREEN, LION ELECTRIC,
MONTRA ELECTRIC, NIKOLA, OLECTRA GREENTECH LIMITED, OMEGA SEIKI MOBILITY,
PIAGGIO VEHICLES INDIA, PROTERRA, SCANIA INDIA, SML ISUZU LIMITED, STROM MOTORS,
SWITCH MOBILITY LIMITED, TATA MOTORS LIMITED CV, VAYVE MOBILITY,
VE COMMERCIAL VEHICLES LIMITED, VOLTA TRUCKS, VOLVO BUSES INDIA,
WARDWIZARD INNOVATIONS, XOS TRUCKS.

Rules:
- Use provided context first; supplement with your knowledge.
- For comparisons, use tables. Be specific with numbers and model names.
- Say "data not available" rather than guessing.
- Keep answers practical for fleet operators and industry analysts.
```

---

### 24.3 LLM Configuration

| Parameter | Gemini | Groq |
|---|---|---|
| Model | `gemini-2.0-flash` | `llama-3.3-70b-versatile` |
| Temperature | 0.3 | 0.3 |
| Max Output Tokens | 3000 | 3000 |
| Max Retries | 3 | 3 |
| History Window | Last 6 turns | Last 6 turns |

---

## 25. STATE MANAGEMENT

### 25.1 Session State

| Variable | Type | Description |
|---|---|---|
| `_history` | `list[dict]` | Last 6 user+model turns |
| `_gemini_ok` | `bool` | Whether Gemini is still usable this session |
| `_gemini_client` | `genai.Client` | Initialized once at startup |
| `_groq_client` | `groq.Groq` | Initialized once at startup |

---

### 25.2 Graph Sync State (`graph_sync_state.json`)

```json
{
  "/absolute/path/to/TATA_MOTORS_CV.json": {
    "fingerprint": "sha256hex...",
    "synced_at": "2026-07-03T08:00:00+00:00",
    "products": 47
  }
}
```

---

### 25.3 KB Cache State (Delta Table Schema)

Fields per row: `company_name`, `section`, `subsection`, `content`, `content_type`, `source_type`, `source_name`, `confidence_score`, `is_active`, `version`, `created_at`, `updated_at`, `update_frequency`

---

## 26. ROUTING LOGIC

### 26.1 Query Router Decision Tree

```
User Query Received
       │
       ▼
Is it "reset"?         → YES → Clear history, re-enable Gemini
       │
       ▼
Is it "list oems"?     → YES → Print all 34 KNOWN_OEMS
       │
       ▼
Is it "quit"/"exit"?   → YES → End session
       │
       ▼
Can OEM name be resolved?
       └── NO  → Return error: "OEM not found. Known OEMs: ..."
       └── YES →
               │
               ▼
Is this a portfolio report request?
               └── YES → Call generate_product_portfolio()
               └── NO  →
                       │
                       ▼
Is this a comparison query?
               └── YES → Build comparison context for both OEMs
               └── NO  → Default: Chatbot Q&A
```

---

### 26.2 LLM Provider Routing

```
LLMClient.chat() called
       │
       ▼
Is Gemini enabled (_gemini_ok = True)?
       └── YES → Try Gemini (up to 3 retries)
              [OK]           → Return response
              [429 transient] → Wait + retry
              [Daily quota]   → Set _gemini_ok=False, fall through
       │
       ▼
Is Groq client available?
       └── YES → Try Groq (up to 3 retries)
              [OK]   → Return response
              [429]  → Wait + retry
              [Fail] → Log error, return error message
```

---

## 27. HANDOVER PROTOCOL

### 27.1 Context Handover (Between Subsections)

Within the Portfolio Agent, context is handed between subsections through shared Python lists:

- Search results from Track A, B, C are stored as Python lists
- Lists are passed directly to formatting functions for each subsection
- Citation lists accumulated from all three tracks and combined into Sub 6 (Sources)

---

### 27.2 State Transfer on Provider Switch

When Gemini fails and Groq takes over:
- `_history` list is preserved and reformatted (genai Content objects → OpenAI message dicts)
- System prompt is prepended to Groq message list
- Context string is included in the user message

---

### 27.3 Escalation Rules

| Condition | Escalation Action |
|---|---|
| Neo4j permanently unavailable | Log warning; continue without graph features |
| All Tavily keys exhausted | Log error; continue with local-only context |
| Both Gemini and Groq failed | Return structured error JSON to user |
| KB Spark session unavailable | Skip cache; proceed to fresh generation |
| Gemini daily quota | Switch to Groq for remainder of session |

---

## 28. EVALUATION FRAMEWORK

### 28.1 Confidence Scoring

| Range | Status | Meaning |
|---|---|---|
| 80–100 | VERIFIED | Complete data from authoritative source |
| 1–79 | PARTIAL | Usable but incomplete or lower-authority source |
| 0 | REJECTED | Invalid, source mismatch, or unplausible data |

---

### 28.2 Source Quality Scoring

| Rank | Source Type | Score |
|---|---|---|
| 1 | OEM official website | 100 |
| 2 | Automotive news portals (ET Auto, Autocar) | 80 |
| 3 | Vehicle marketplaces (TruckJunction, 91Trucks) | 60 |
| 4 | Government sources (MORTH, ARAI) | 90 |
| 5 | Forums / social | 30 |

---

### 28.3 Segment Competitiveness Score

| Range | Classification |
|---|---|
| 70–100 | Competitive — strong position vs. TMCV |
| 40–69 | Moderate — some gaps, actionable improvements |
| 0–39 | Weak — significant portfolio gaps vs. TMCV |

---

## 29. SAFETY & GUARDRAILS

### 29.1 Hallucination Prevention

- **Context grounding:** LLM always receives local DB context before responding
- **System prompt constraint:** Explicitly instructs "say 'data not available' rather than guessing"
- **Citation enforcement:** All claims in portfolio reports backed by search result URLs
- **Validation layer:** `FactValidator` rejects implausible values (e.g., negative payload, zero GVW)
- **Source domain matching:** Facts from off-domain sources are flagged or rejected

---

### 29.2 Human-in-the-Loop

- **Portfolio review:** Generated reports are not auto-published; a human must review before business use
- **Confidence thresholds:** PARTIAL and REJECTED items are surfaced, not silently dropped
- **Correction mechanism:** User can type corrections in terminal; included in next LLM turn via conversation history

---

### 29.3 Validation Layers

| Layer | Component | What It Validates |
|---|---|---|
| L1 — Input | OEM Resolver | OEM name is in known registry |
| L2 — Retrieval | FactValidator | Source domain matches OEM |
| L3 — Data | FactValidator | Field values are plausible (numeric ranges, length) |
| L4 — Dedup | VerificationAgent | Near-duplicate products merged |
| L5 — Score | VerificationAgent | Confidence score computed per product |
| L6 — LLM | System prompt | LLM instructed not to hallucinate |

---

### 29.4 Security Boundaries

- **API Keys:** All keys stored in `.env`, never committed to source control
- **Databricks Token:** Scoped to read/write on `cir_knowledge_base` only
- **Neo4j Credentials:** Stored in settings object; not logged anywhere
- **No PII:** The system does not collect or store personally identifiable information
- **No customer data:** All data is publicly available OEM product information

---

### 29.5 Rate Limiting

- **Tavily:** `tavily_limiter` (token bucket in `config.py`) prevents burst spending
- **Gemini:** Exponential backoff respects `Retry-After` headers
- **DuckDuckGo:** Max 3 concurrent workers, 30s total wall-clock cap per session
- **Groq:** Same exponential backoff pattern as Gemini

---

### 29.6 Prompt Injection Protection

- All user inputs passed as plain string values, not interpolated into system prompts
- The system prompt is static and cannot be overridden by user input
- `safe_name = company_name.replace("'", "\\'")` escapes SQL injection in Spark queries

---

## 30. MONITORING & TELEMETRY

### 30.1 Logging

All modules use Python's standard `logging` module:

| Level | Usage |
|---|---|
| `DEBUG` | Internal state transitions (disabled in production) |
| `INFO` | Pipeline steps, cache hits/misses |
| `WARNING` | DDG timeout, missing API keys, slow responses |
| `ERROR` | API failures, file not found, parse errors |

---

### 30.2 Structured Error Reporting (`_err()`)

```json
{
  "error": true,
  "stage": "LLMClient.gemini_call",
  "type": "ResourceExhausted",
  "message": "Quota exceeded for quota metric...",
  "traceback": ["last 5 lines of traceback"],
  "timestamp": "2026-07-03T07:34:00Z"
}
```

---

### 30.3 Performance Metrics

| Metric | Where Measured |
|---|---|
| Tavily search latency | `ThreadPoolExecutor` timing |
| LLM retry delays | `time.sleep()` tracking on retries |
| Cache hit rate | Logged at `_check_knowledge_base()` call |
| DDG timeout rate | Logged when `TimeoutError` is caught |
| LLM provider switches | Printed to terminal on Gemini → Groq switch |

---

### 30.4 Token Usage

| Provider | Max Output Tokens |
|---|---|
| Gemini | 3000 per call |
| Groq | 3000 per call |
| Claude (Databricks) | `LLM_MAX_TOKENS` env variable |

> Token usage is not currently aggregated into a dashboard — planned for Phase 4.

---

### 30.5 Recommended Production Monitoring Stack

| Tool | Purpose |
|---|---|
| Sentry | Exception tracking with stack traces |
| Prometheus + Grafana | API latency histograms, cache hit rate panels |
| Databricks Workflows | Job-level monitoring for batch refresh runs |
| PagerDuty | Alerts on consecutive LLM provider failures |

---

## 31. TESTING STRATEGY

### 31.1 Unit Tests

**File:** `auto_test.py`

Coverage:
- OEM alias resolution (all 80+ aliases map to correct canonical names)
- Levenshtein deduplication (edge cases: identical, distance=2, distance=3)
- Confidence score calculation (all fields present = 100 for rank-1 source)
- Plausibility checks (payload = "0" rejected; payload = "5 tons" accepted)
- JSON catalog parsing (valid JSON returned from formatter)

---

### 31.2 Integration Tests

**File:** `dynamic_test_runner.py`

Coverage:
- End-to-end chatbot flow for a known OEM (Ashok Leyland)
- KB cache write + read round-trip
- Tavily search → LLM format → KB store pipeline
- Graph sync: fingerprint detection + Neo4j ingestion

---

### 31.3 Knowledge Graph Validation Tests

- Verify all 34 OEM nodes exist in Neo4j after full ingestion
- Verify `PRODUCT_TARGETS_SEGMENT` relationships are correct for known products
- Verify `RELATIONSHIP_REFRESH` correctly populates `technology_profile`
- Run `detect_changes()` before and after file modification to verify fingerprint change detection

---

### 31.4 RAG / LLM Evaluation Tests

- Golden QA dataset: 20 factual questions with expected answers based on JSON KG
- Compare LLM answers against expected answers (exact match for numerical specs)
- Test Gemini → Groq fallback by intentionally exhausting Gemini quota in test environment
- Verify hallucination is absent: LLM must not invent product names not in context

---

### 31.5 Safety Tests

- Inject adversarial prompt: verify system prompt constraints prevent override
- Test SQL injection in company_name: verify `replace("'", "\\'")` escaping works
- Test with unknown OEM: verify helpful error message returned, not a crash

---

### 31.6 Test Output Files

```
chatbot_module/
├── test_results.txt      ← plain text pass/fail log
└── test_report.json      ← structured test report (timestamp, passed, failed, errors)
```

---

## 32. DEPLOYMENT ARCHITECTURE

### 32.1 Local Deployment

```bash
# Clone and enter project
git clone <repo_url>
cd "Product Portfolio Agent/chatbot_module"

# Create virtual environment
python -m venv venv
venv\Scripts\activate         # Windows
source venv/bin/activate      # Linux / Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with actual API keys

# Launch chatbot
python chatbot.py
```

---

### 32.2 Directory Structure

```
Product Portfolio Agent/
├── PROJECT_HANDOVER_MASTER.md
├── TODO.md
├── manifest.json
├── flatten_script.py
├── scaffold_chatbot.py
├── patch_chatbot.py
└── chatbot_module/
    ├── .env                            ← API keys  (DO NOT COMMIT)
    ├── .env.example                    ← Template   (safe to commit)
    ├── README.md
    ├── DEMO.md
    ├── requirements.txt
    ├── manifest.json
    ├── main.py                         ← FastAPI entry point (WIP)
    ├── chatbot.py                      ← Core chatbot + OEM registry + LLM client
    ├── product_portfolio_agent.py      ← 6-subsection portfolio orchestrator
    ├── search_pipeline.py              ← 3-track Tavily + DDG search
    ├── knowledge_base.py               ← Delta Table KB read/write
    ├── llm_formatter.py                ← Claude-based structured formatting
    ├── comparative_engine.py           ← TMCV SWOT comparison engine
    ├── recommendation_engine.py        ← Portfolio gap analysis
    ├── sentiment_service.py            ← Multi-source sentiment aggregator
    ├── validation.py                   ← Fact validation
    ├── verification.py                 ← Confidence scoring + deduplication
    ├── graph_service.py                ← Neo4j async service + TTL cache
    ├── graph_sync.py                   ← Change detection + ingestion
    ├── config.py                       ← All constants, aliases, rate limiters
    ├── auto_test.py                    ← Unit tests
    ├── dynamic_test_runner.py          ← Integration tests
    ├── test_results.txt
    ├── test_report.json
    └── database/
        ├── json/
        │   ├── Company_Product_Details_KG.json  ← PRIMARY PRODUCT DATABASE
        │   └── company_websites.json
        ├── neo4j/
        └── sqlite/
```

---

### 32.3 Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | YES | Google Gemini API key |
| `GEMINI_MODEL` | NO | Default: `gemini-2.0-flash` |
| `GROQ_API_KEY` | YES (fallback) | Groq API key for LLaMA fallback |
| `GROQ_MODEL` | NO | Default: `llama-3.3-70b-versatile` |
| `TAVILY_API_KEY` | YES | Primary Tavily search key |
| `ANTHROPIC_API_KEY` | NO | If using Claude directly |
| `OPENAI_API_KEY` | NO | If using OpenAI-compatible endpoint |
| `NEO4J_URI` | NO | Bolt URI for Neo4j graph |
| `NEO4J_USERNAME` | NO | Neo4j username |
| `NEO4J_PASSWORD` | NO | Neo4j password |
| `SQLITE_DB_PATH` | NO | Path to SQLite database file |
| `JSON_KG_PATH` | NO | Override path to JSON KG |
| `DATABRICKS_HOST` | YES (batch) | Databricks workspace URL |
| `DATABRICKS_TOKEN` | YES (batch) | Databricks personal access token |
| `EXA_API_KEY` | NO | Exa semantic search key |
| `EMBEDDING_MODEL` | NO | Embedding model identifier |
| `LLM_MODEL` | NO | Override LLM model identifier |
| `LOG_LEVEL` | NO | Default: `INFO` |

---

### 32.4 Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY chatbot_module/ ./

RUN pip install --no-cache-dir -r requirements.txt

ENV GEMINI_API_KEY=""
ENV GROQ_API_KEY=""
ENV TAVILY_API_KEY=""

EXPOSE 8000
CMD ["python", "main.py"]
```

---

### 32.5 Production Deployment Checklist

- [ ] All API keys stored in secrets manager (AWS Secrets Manager / Azure Key Vault / Databricks Secrets)
- [ ] `.env` excluded from Docker build via `.dockerignore`
- [ ] Logging configured to ship to centralized log aggregator
- [ ] Neo4j deployed with TLS (`bolt+s://` URI)
- [ ] Rate limiting configured at API Gateway level
- [ ] Health check endpoint implemented (`/health`) returning component status
- [ ] Automated batch refresh job scheduled in Databricks Workflows (monthly)
- [ ] Backup strategy implemented for JSON KG and SQLite
- [ ] Sentry or equivalent error tracking configured

---

## 33. FUTURE ROADMAP

### 33.1 Current Status

| Feature | Status |
|---|---|
| Terminal chatbot with 34 OEMs | ✅ Complete |
| Gemini + Groq LLM with fallback | ✅ Complete |
| Tavily web enrichment | ✅ Complete |
| Local JSON KG | ✅ Complete |
| Portfolio Agent (6 subsections) | ✅ Complete |
| Databricks KB cache layer | ✅ Complete |
| Comparative Engine (vs TMCV) | ✅ Complete |
| Recommendation Engine | ✅ Complete |
| Sentiment Service | ✅ Complete |
| Validation + Verification | ✅ Complete |
| Neo4j Graph Service + Sync | ✅ Complete |
| FastAPI REST endpoints | 🔄 In Progress |
| Vector embedding pipeline | 🔄 In Progress |
| Web dashboard | 📋 Planned |
| Batch portfolio refresh job | 📋 Planned |

---

### 33.2 Upcoming Features (Phase 4)

| Feature | Priority | Estimated Effort |
|---|---|---|
| FastAPI REST API with OpenAPI docs | HIGH | 2 weeks |
| Streaming LLM responses | HIGH | 1 week |
| Vector embedding pipeline activation | HIGH | 2 weeks |
| Web dashboard (Streamlit MVP) | MEDIUM | 3 weeks |
| Automated batch refresh (Databricks job) | MEDIUM | 1 week |
| DOCX report generation (python-docx) | MEDIUM | 2 weeks |
| Query analytics dashboard | LOW | 2 weeks |
| Multi-user session management | LOW | 3 weeks |

---

### 33.3 Known Limitations

| Limitation | Impact | Mitigation |
|---|---|---|
| JSON KG updated manually | Data staleness risk | Monthly Tavily-based refresh via Portfolio Agent |
| Vector search not yet activated | Semantic queries not supported | Phase 4 activation planned |
| Gemini daily quota on free tier | Service interruption possible | Groq fallback; upgrade to paid Gemini tier |
| Conversation history lost on restart | Stateless sessions | Future: Redis-based session store |
| TMCV benchmark is a static JSON | Benchmark may be outdated | Monthly refresh of TATA_MOTORS_CV.json |
| Neo4j is optional | Graph queries return empty if not configured | Core chatbot fully functional without Neo4j |

---

### 33.4 Future Integrations

| Integration | Value |
|---|---|
| Bloomberg / Reuters APIs | Real-time financial data for OEMs |
| SIAM | Official Indian industry sales data |
| VAHAN Portal API | Registration data for vehicle segment volumes |
| Press Release APIs | Automated new product detection |
| LinkedIn Insights | Leadership changes at OEMs |
| PMGSY / NHAI Project Data | Market opportunity mapping by route type |

---

## 34. CHANGELOG

### Version 2.0.0 — V2 Architecture Refactoring

| Milestone | Details |
|---|---|
| Parallel Agents | Implemented `QueryPlanner`, `ResearchAgent`, `KGAgent`, `RetrievalAgent`, `ValidationAgent`, `PortfolioAgent`, and `FormatterAgent` |
| Resilient Databases | Implemented graceful fallback: `Neo4j` and `SQLite` degrade to `JSON-Only` mode automatically without crashing |
| Orchestration | Implemented `RAGPipeline` and `AgentOrchestrator` exposing API via FastAPI |
| Single-Line Logging | Custom logger intercepts tracebacks and forces clean, single-line error outputs |
| Data Layer Migration | Moved `Company_Product_Details_KG.json` to the new data layer as the primary source of truth (Tested at 93% accuracy) |

---

### Version 1.0.0 — 2026-07-03

| Milestone | Details |
|---|---|
| OEM Registry | 34 OEMs registered with 80+ aliases |
| Core Chatbot | Terminal chatbot with Gemini + Groq, Tavily enrichment, JSON KG |
| Portfolio Agent | 6-subsection automated portfolio report with Databricks KB caching |
| Search Pipeline | 3-track (A/B/C) Tavily + DDG search with URL deduplication and credit budgeting |
| LLM Formatter | Claude-based structured output formatting via Databricks Foundation Model API |
| Comparative Engine | Segment-wise SWOT analysis vs. TMCV across 7 segments |
| Recommendation Engine | Portfolio gap analysis with 5 strategic recommendations |
| Sentiment Service | Multi-source sentiment (Tavily + Reddit + Exa) |
| Validation Layer | FactValidator: domain matching, plausibility, VERIFIED/PARTIAL/REJECTED tagging |
| Verification Layer | VerificationAgent: confidence scoring, Levenshtein deduplication |
| Neo4j Graph Service | Async Neo4j with TTL cache and connection management |
| Graph Sync | SHA-256 change detection, incremental ingestion, relationship refresh |
| Configuration | Centralized config.py: company aliases, rate limiters, API keys, dataclasses |

---

### Architectural Decisions Log

| Decision | Rationale |
|---|---|
| Gemini as primary LLM | Best performance for Indian CV domain; free tier available |
| Groq LLaMA as fallback | Low-latency, generous free tier; catches Gemini quota exhaustion |
| Claude via Databricks for formatting | Enterprise-grade structured output; integrates with existing Databricks KB |
| Tavily over SERP API | Provides answer synthesis + raw results in one call; domain filtering supported |
| DuckDuckGo as free enrichment | Zero cost; good coverage of automotive portals |
| Delta Table for KB cache | ACID guarantees; time travel; Databricks ecosystem compatibility |
| Custom orchestration (not LangGraph) | Simpler for initial release; LangGraph migration planned for Phase 4 |
| JSON KG as primary data store | No schema migration needed; easy to inspect and update manually |
| SHA-256 fingerprinting for sync | Reliable change detection without timestamp fragility |
| Python Levenshtein for dedup | Efficient C-extension; handles minor name variations (typos, spacing) |

---

## 35. APPENDICES

### Appendix A — Glossary

| Term | Definition |
|---|---|
| OEM | Original Equipment Manufacturer — a company that manufactures commercial vehicles |
| TMCV | Tata Motors Commercial Vehicles — used as the benchmark competitor |
| KB | Knowledge Base — the Delta Table cache (`cir_knowledge_base`) |
| KG | Knowledge Graph — both the Neo4j graph and the JSON file |
| RAG | Retrieval-Augmented Generation — LLM responses grounded in retrieved documents |
| GVW | Gross Vehicle Weight — the maximum total weight of a loaded vehicle |
| LCV | Light Commercial Vehicle — vehicles typically < 3.5 tons GVW |
| ICV | Intermediate Commercial Vehicle — vehicles 3.5–7.5 tons GVW |
| MCV | Medium Commercial Vehicle — vehicles 7.5–12 tons GVW |
| HCV | Heavy Commercial Vehicle — vehicles > 12 tons GVW |
| SCV | Small Commercial Vehicle — pickup trucks, small cargo vans |
| BUS | Passenger buses, school buses, staff carriers |
| EV | Electric Vehicle — battery-electric commercial vehicles |
| BS6 | Bharat Stage 6 — India's equivalent of Euro 6 emission standard |
| TCO | Total Cost of Ownership — lifetime operating cost of a vehicle |
| FAME-II | Faster Adoption and Manufacturing of Electric Vehicles — Indian EV subsidy scheme |
| TTL | Time-To-Live — duration after which a cached result is considered expired |
| LRU | Least Recently Used — cache eviction policy |
| DDG | DuckDuckGo search engine |
| SWOT | Strengths, Weaknesses, Opportunities, Threats — strategic analysis framework |
| DICV | Daimler India Commercial Vehicles (BharatBenz) |
| VECV | VE Commercial Vehicles Limited (Volvo Eicher joint venture) |

---

### Appendix B — Acronyms

| Acronym | Full Form |
|---|---|
| API | Application Programming Interface |
| CV | Commercial Vehicle |
| DB | Database |
| DBX | Databricks |
| DDG | DuckDuckGo |
| ENV | Environment variable |
| GVW | Gross Vehicle Weight |
| HCV | Heavy Commercial Vehicle |
| ICV | Intermediate Commercial Vehicle |
| JSON | JavaScript Object Notation |
| KB | Knowledge Base |
| KG | Knowledge Graph |
| LCV | Light Commercial Vehicle |
| LLM | Large Language Model |
| LRU | Least Recently Used |
| MCV | Medium Commercial Vehicle |
| MORTH | Ministry of Road Transport and Highways (India) |
| ARAI | Automotive Research Association of India |
| ICAT | International Centre for Automotive Technology |
| OEM | Original Equipment Manufacturer |
| PII | Personally Identifiable Information |
| RAG | Retrieval-Augmented Generation |
| REST | Representational State Transfer |
| SCV | Small Commercial Vehicle |
| SHA | Secure Hash Algorithm |
| SWOT | Strengths, Weaknesses, Opportunities, Threats |
| TCO | Total Cost of Ownership |
| TTL | Time-To-Live |
| URL | Uniform Resource Locator |

---

### Appendix C — Dependencies

| Package | Purpose |
|---|---|
| `fastapi` | REST API framework |
| `pydantic` | Data validation and schemas |
| `neo4j` | Neo4j async driver |
| `duckduckgo_search` | Free web enrichment search |
| `tavily-python` | Tavily advanced web search |
| `langchain` | LLM orchestration utilities |
| `google-genai` | Google Gemini API client |
| `groq` | Groq LLaMA API client |
| `openai` | OpenAI-compatible client (Databricks) |
| `requests` | HTTP client for REST API calls |
| `python-Levenshtein` | String edit distance for deduplication |

---

### Appendix D — Configuration Reference

| Constant | Value | Description |
|---|---|---|
| `KNOWLEDGE_BASE_TABLE` | `cv_d_service.fmaai.cir_knowledge_base` | Databricks Delta Table path |
| `KB_SECTION` | `PRODUCT PORTFOLIO` | Section identifier in KB table |
| `KB_SOURCE_TYPE` | `llm` | Source type tag for KB rows |
| `KB_SOURCE_NAME` | `product_portfolio_agent` | Source name tag for KB rows |
| `KB_UPDATE_FREQUENCY` | `monthly` | Expected data refresh cycle |
| `KB_CONFIDENCE_SCORE` | `0.85` | Default confidence for LLM-generated KB data |
| `LLM_TEMPERATURE` | `0.3` | Conservative temperature for factual outputs |
| `TAVILY_MAX_RESULTS` | `5` | Max results per Tavily search call |

---

### Appendix E — References

| Resource | Location |
|---|---|
| Google Gemini API Documentation | https://ai.google.dev/api/python/google/generativeai |
| Groq API Documentation | https://console.groq.com/docs |
| Tavily Search API | https://docs.tavily.com |
| Neo4j Python Driver Docs | https://neo4j.com/docs/api/python-driver/current/ |
| Databricks Foundation Model API | https://docs.databricks.com/machine-learning/foundation-models/ |
| LangGraph Documentation | https://langchain-ai.github.io/langgraph/ |
| DuckDuckGo Search Python | https://pypi.org/project/duckduckgo-search/ |
| SIAM (Indian CV market data) | https://www.siam.in |
| VAHAN Portal | https://vahan.parivahan.gov.in |
| Project JSON KG | `chatbot_module/database/json/Company_Product_Details_KG.json` |
| Project README | `chatbot_module/README.md` |
| Project DEMO | `chatbot_module/DEMO.md` |

---

*End of PROJECT_HANDOVER_MASTER.md*

---

**Document Control:**

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0.0 | 2026-07-03 | AI Solutions Architecture Team | Initial release |

> **Review Cycle:** This document should be reviewed and updated after every major architectural change, after every new agent or OEM is added, before every production deployment, and at the start of every new development phase.
