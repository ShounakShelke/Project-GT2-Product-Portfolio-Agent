# agent.md

**Path:** `docs\agent.md`

# DRAF Agent Inventory

This file lists the active and scaffolded agents/services in the DRAF backend after the Phase-10 Dynamic Response Style update.

## Query And Planning

| Agent | Path | Status | Responsibility |
|---|---|---|---|
| Query Router | `backend/app/agents/query_router.py` | Active | Classifies product, comparison, portfolio, procurement, fleet, strategy, market, and out-of-scope queries. |
| Planner Agent | `backend/app/agents/planner.py` | Active | Creates workflow stages and inserts procurement/fleet/strategy stages based on intent facets. |
| Research Agent | `backend/app/agents/research_agent.py` | Active | Orchestrates the full 16-stage pipeline (discovery, extraction, validation, recovery, analysis, reporting). |

## Discovery And Reading

| Agent | Path | Status | Responsibility |
|---|---|---|---|
| Discovery Agent | `backend/app/agents/discovery.py` | Active | Returns verified seed sources and registry evidence sources. |
| OEM Discovery Agent | `backend/app/agents/oem_discovery_agent.py` | Active/scaffold | Provides recursive domain-bound OEM discovery. |
| Web Reader | `backend/app/agents/reader.py` | Active | Reads HTML/seed text into raw documents. |
| PDF Reader | `backend/app/agents/reader.py` | Active | Extracts PDF text with PyMuPDF fallback behavior. |

## Extraction, Validation, And Recovery

| Agent | Path | Status | Responsibility |
|---|---|---|---|
| Extraction Agent | `backend/app/agents/extraction.py` | Active | Extracts seed products and document-derived vehicle families. |
| Multi-Tier Recovery Pipeline | `backend/app/services/portfolio_intelligence.py` | Active | Orchestrates Batched LLM field recovery (Tier 5) for payload, price, and applications. |
| Tiered Scraper Mixin | `backend/app/utils/scraper_utils.py` | Active | Provides centralized live search capabilities via Tavily/Firecrawl with timeout boundaries. |
| Application/Payload/Price Recovery | `backend/app/agents/recovery.py` | Active | Infers usage profiles and mathematically checks payloads/pricing aliases (`Payload = GVW - Kerb Weight`). |
| GVW Recovery Agent | `backend/app/agents/gvw_recovery.py` | Active | Derives GVW, GCW, and GTW combinations from payload algorithms. |
| Fact Validator | `backend/app/agents/validation.py` | Active | Marks facts verified, partial, or rejected based on source tiers. |
| Navigation/Menu Cleaner Agents | `backend/app/agents/product_validation.py` | Active | Detects and converts menu/navigation pollution to `REJECT`. |
| Conflict Resolution Agent | `backend/app/agents/conflict_resolution.py` | Active | Scores conflicting facts and records accepted/rejected evidence without dropping alternatives. |
| Upcoming Model Agent | `backend/app/agents/upcoming_model.py` | Active | Extracts future vehicle candidates from trusted sources and drops OEM-parent name matches. |

## Intelligence And Analysis

| Agent | Path | Status | Responsibility |
|---|---|---|---|
| Competitive Analysis Agent | `backend/app/agents/competitive_analysis.py` | Active | Performs market positioning checks, competitor mapping, and SWOT generation. |
| Procurement Analysis Agent | `backend/app/agents/procurement_analysis.py` | Active | Generates numeric operational fit, commercial fit, scalability, and risk scores. |
| Decision Agent | `backend/app/agents/decision.py` | Active | Combines procurement axes into a DecisionSummary and TrustScore; guards against blind battery recommendations. |
| Response Style Agent | `backend/app/agents/response_style.py` | Active | Classifies queries into 10 dynamic styles (e.g. FACT_QUERY, PROCUREMENT_QUERY) to shape LLM output formatting. |

## Knowledge And Retrieval

| Agent/Service | Path | Status | Responsibility |
|---|---|---|---|
| Product Registry Service | `backend/app/services/product_registry.py` | Active | Persistent product, fact, source, and conflict registry (Single Source of Truth). |
| Knowledge Graph Service | `backend/app/services/knowledge_graph.py` | Active | Builds graph entities and canonical relationships (`owns`, `manufactures`, `supports`, `used_for`). |
| Hybrid Retrieval Service | `backend/app/retrieval/hybrid_retrieval.py` | Active | Combines structured registry, graph relationships, and vector retrieval into a prioritized context. |
| Vector Service | `backend/app/vector/vector_service.py` | Active | Stores/searches local retrieval units. |

## Reporting And Portfolio

| Agent/Service | Path | Status | Responsibility |
|---|---|---|---|
| Report Agent | `backend/app/agents/report_agent.py` | Active | Produces standard analyst-style answers and templates. |
| Portfolio Intelligence Service | `backend/app/services/portfolio_intelligence.py` | Active | Builds grouped registry-backed portfolio reports by vehicle category. |
| Portfolio DOCX Builder | `backend/app/services/portfolio_docx.py` | Active | Generates high-quality DOCX catalogues from portfolio reports. |
| Image Intelligence Service | `backend/app/services/image_intelligence.py` | Active/provider-gated | Parses image candidates and validates with Gemini Vision when enabled. |

## Live Provider Services

| Service | Path | Status | Responsibility |
|---|---|---|---|
| Live Research Service | `backend/app/services/live_research.py` | Provider-gated | Integrates Tavily/Firecrawl discovery and formats multi-section consultant prompts for Gemini/Groq. |

## Roadmap Agents

These are represented by scaffolding or service hooks but need deeper production implementation:

- Admin Review Agent UI and workflow automation.
- Vehicle Category Agent with stronger segment boundaries.
- TCO (Total Cost of Ownership) Module / Agent.
- Regulatory & Compliance Data Agent.
- Observability dashboard agent for metrics visualization.
