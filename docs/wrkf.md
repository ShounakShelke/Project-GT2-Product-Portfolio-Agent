# DRAF Workflow And File Map

## App Workflow

```text
User enters query
  -> frontend/src/components/draf/DrafWorkstation.tsx
  -> draf-system.log chatbot channel
  -> frontend/src/lib/draf-api.ts
  -> POST /query/stream
  -> backend/app/api/routes.py
  -> backend/app/agents/research_agent.py
  -> local discovery + Tavily/Firecrawl live search
  -> reader / ingestion / extraction / validation / graph / retrieval
  -> Gemini generation with Groq fallback
  -> structured report
```

Portfolio generation is separate from chatbot:

```text
OEM name
  -> frontend Portfolio Generator
  -> column add/edit/delete controls
  -> draf-system.log portfolio channel
  -> POST /portfolio/preview
  -> PortfolioIntelligenceService
  -> grouped category PortfolioReport JSON
  -> scrollable catalogue preview
  -> POST /portfolio/docx
  -> same intelligence report reused for DOCX category tables
  -> View / Download actions in the right panel
```

The Portfolio Generator keeps OEM name and document state fixed while the grouped preview and column controls scroll.

## Important Runtime Files

| Area | Path |
|---|---|
| OEM registry | `backend/app/config/oem_registry.json` |
| Query orchestration | `backend/app/agents/research_agent.py` |
| Query routing | `backend/app/agents/query_router.py` |
| Discovery | `backend/app/agents/discovery.py` |
| Recursive discovery agent | `backend/app/agents/oem_discovery_agent.py` |
| Extraction | `backend/app/agents/extraction.py` |
| Official bootstrap evidence | `backend/app/services/registry_evidence.py` |
| Seed fallback demo data | `backend/app/services/catalog.py` |
| OEM coverage/maturity | `backend/app/services/oem_coverage.py` |
| Portfolio intelligence | `backend/app/services/portfolio_intelligence.py` |
| Image intelligence | `backend/app/services/image_intelligence.py` |
| Portfolio DOCX builder | `backend/app/services/portfolio_docx.py` |
| Knowledge graph | `backend/app/services/knowledge_graph.py` |
| Hybrid retrieval | `backend/app/retrieval/hybrid_retrieval.py` |
| Ingestion framework | `backend/app/ingestion/framework.py` |
| Ingestion runner | `backend/app/ingestion/pipeline_runner.py` |
| Ingestion scheduler | `backend/app/ingestion/scheduler.py` |
| Ingestion CLI | `backend/scripts/draf_ingestion_pipeline.py` |
| Frontend workstation | `frontend/src/components/draf/DrafWorkstation.tsx` |
| Portfolio Generator UI | `frontend/src/components/draf/AgentTerminal.tsx` |
| Streaming API client | `frontend/src/lib/draf-api.ts` |

## Visible Workflow Steps

These still run inside the chatbot backend stream. The right panel no longer renders them as a workflow tracker; it shows the Portfolio Generator document workspace instead.

```text
Analyzing Query
Planning Research Strategy
Searching Official Sources
Discovering Product Pages
Reading Webpages
Reading Brochures/PDFs
Extracting Facts
Cross-validating Evidence
Updating Knowledge Graph
Assembling Hybrid Retrieval Context
Generating Answer
Preparing Source Summary
Research Complete
```

Additional planner labels may appear for:

- Portfolio Agent
- Fleet Planning Agent
- Procurement Agent
- Strategy Agent

## Debug Workflow

Use these endpoints when an answer looks incomplete:

```text
GET /admin/oem-coverage
GET /admin/discovery-status
GET /admin/retrieval-diagnostics?query={query}
POST /admin/run-ingestion?oem={name}
```

## Enterprise Target Workflow

The current app still uses request-time research for many flows. The production target is:

```text
daily OEM/source schedule
  -> ingestion service discovers pages, PDFs, brochures, images, tenders, and dealer records
  -> extraction service runs source-specific parsers
  -> validation service verifies facts, images, and conflicts
  -> admin review queue handles low-confidence or disputed facts
  -> knowledge service stores accepted/rejected values, graph links, embeddings, and audit history
  -> reporting/query services answer from persistent knowledge first
```

Enterprise work still needed includes source-specific adapters for every OEM/source, persistent conflict resolution, admin review UI, and observability dashboards for source, extraction, quality, performance, and failure metrics.
