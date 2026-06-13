# DRAF Agent Inventory

This file lists the active and scaffolded agents/services in the DRAF backend after the Phase-3 persistent intelligence update.

## Query And Planning

| Agent | Path | Status | Responsibility |
|---|---|---|---|
| Query Router | `backend/app/agents/query_router.py` | Active | Classifies product, comparison, portfolio, procurement, fleet, strategy, market, and out-of-scope queries. |
| Planner Agent | `backend/app/agents/planner.py` | Active | Creates workflow stages and inserts procurement/fleet/strategy stages. |
| Research Agent | `backend/app/agents/research_agent.py` | Active | Orchestrates query-time discovery, reading, extraction, validation, registry persistence, graph/retrieval, and reporting. |

## Discovery And Reading

| Agent | Path | Status | Responsibility |
|---|---|---|---|
| Discovery Agent | `backend/app/agents/discovery.py` | Active | Returns verified seed sources and registry evidence sources. |
| OEM Discovery Agent | `backend/app/agents/oem_discovery_agent.py` | Active/scaffold | Provides recursive domain-bound OEM discovery. |
| Web Reader | `backend/app/agents/reader.py` | Active | Reads HTML/seed text into raw documents. |
| PDF Reader | `backend/app/agents/reader.py` | Active | Extracts PDF text with PyMuPDF fallback behavior. |

## Extraction And Validation

| Agent | Path | Status | Responsibility |
|---|---|---|---|
| Extraction Agent | `backend/app/agents/extraction.py` | Active | Extracts seed products and document-derived vehicle families. |
| Fact Validator | `backend/app/agents/validation.py` | Active | Marks facts verified, partial, or rejected. |
| Navigation Detector Agent | `backend/app/agents/product_validation.py` | Active | Detects menu/navigation pollution. |
| Menu Cleaner Agent | `backend/app/agents/product_validation.py` | Active | Converts polluted field values to `REJECT`. |
| Product Validator Agent | `backend/app/agents/product_validation.py` | Active | Rejects non-product rows before registry storage. |
| Conflict Resolution Agent | `backend/app/agents/conflict_resolution.py` | Scaffolded/active utility | Scores conflicting facts and records accepted/rejected evidence. |
| Upcoming Model Agent | `backend/app/agents/upcoming_model.py` | Active | Extracts future vehicle/product candidates from trusted upcoming-product sources. |

## Knowledge And Retrieval

| Agent/Service | Path | Status | Responsibility |
|---|---|---|---|
| Product Registry Service | `backend/app/services/product_registry.py` | Active | Persistent product, fact, source, image, conflict, review, job, and report registry. |
| Knowledge Graph Service | `backend/app/services/knowledge_graph.py` | Active | Builds graph entities and relationships. |
| Hybrid Retrieval Service | `backend/app/retrieval/hybrid_retrieval.py` | Active | Combines structured, exact, graph, and vector retrieval. |
| Vector Service | `backend/app/vector/vector_service.py` | Active | Stores/searches local retrieval units. |

## Reporting And Portfolio

| Agent/Service | Path | Status | Responsibility |
|---|---|---|---|
| Report Agent | `backend/app/agents/report_agent.py` | Active | Produces analyst-style answers and recommendations. |
| Portfolio Intelligence Service | `backend/app/services/portfolio_intelligence.py` | Active | Builds grouped registry-backed portfolio reports. |
| Portfolio DOCX Builder | `backend/app/services/portfolio_docx.py` | Active | Generates DOCX catalogues from portfolio reports. |
| Image Intelligence Service | `backend/app/services/image_intelligence.py` | Active/provider-gated | Parses image candidates and validates with Gemini Vision when enabled. |

## Ingestion And Source Adapters

| Agent/Service | Path | Status | Responsibility |
|---|---|---|---|
| Ingestion Framework | `backend/app/ingestion/framework.py` | Active | Normalizes source documents into ingestion records. |
| Ingestion Pipeline Runner | `backend/app/ingestion/pipeline_runner.py` | Active | Runs OEM ingestion and writes products to registry when a DB session is supplied. |
| Continuous Ingestion Scheduler | `backend/app/ingestion/scheduler.py` | Scaffolded | Defines daily OEM ingestion jobs. |
| Source Adapter Registry | `backend/app/extractors/source_adapters.py` | Scaffolded | Routes URLs to OEM, government, commercial, and dealer adapter metadata. |

## Live Provider Services

| Service | Path | Status | Responsibility |
|---|---|---|---|
| Live Research Service | `backend/app/services/live_research.py` | Provider-gated | Tavily/Firecrawl discovery and Gemini/Groq synthesis. |
| Image Intelligence Service | `backend/app/services/image_intelligence.py` | Provider-gated | Google CSE/Tavily image discovery and Gemini Vision validation. |

## Roadmap Agents

These are represented by scaffolding or service hooks but need deeper production implementation:

- Admin Review Agent UI and workflow automation.
- Payload Recovery Agent with source-specific recovery adapters.
- Vehicle Category Agent with stronger GVW/payload/application classification.
- Procurement Recommendation Agent V2 with persisted weighted scoring.
- Observability dashboard agent for metrics visualization.
