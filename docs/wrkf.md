# DRAF Workflow And File Map

## Chatbot Workflow

```text
frontend workstation
  -> POST /query/stream
  -> ResearchAgent
  -> discovery / reader / extraction / validation
  -> ProductRegistryService upsert
  -> graph + retrieval
  -> ReportAgent
  -> Answer + Sources
```

## Portfolio Workflow

```text
Portfolio Generator
  -> POST /portfolio/preview
  -> ProductRegistryService lookup
  -> shared bootstrap only if empty
  -> grouped PortfolioReport
  -> POST /portfolio/docx
  -> same registry-backed report
```

## Key Files

| Area | Path |
|---|---|
| API routes | `backend/app/api/routes.py` |
| Registry service | `backend/app/services/product_registry.py` |
| Registry models | `backend/app/models/knowledge.py` |
| Research agent | `backend/app/agents/research_agent.py` |
| Validation/menu guards | `backend/app/agents/product_validation.py` |
| Conflict resolver | `backend/app/agents/conflict_resolution.py` |
| Upcoming models | `backend/app/agents/upcoming_model.py` |
| Portfolio intelligence | `backend/app/services/portfolio_intelligence.py` |
| DOCX builder | `backend/app/services/portfolio_docx.py` |
| Source adapters | `backend/app/extractors/source_adapters.py` |
| Frontend workstation | `frontend/src/components/draf/DrafWorkstation.tsx` |
| API client | `frontend/src/lib/draf-api.ts` |

## Enterprise Workflow Target

```text
scheduled ingestion
  -> source-specific adapters
  -> extraction
  -> validation and conflict resolution
  -> admin review queue
  -> product registry
  -> graph/vector refresh
  -> chatbot and portfolio reports
  -> observability metrics
```

## Current Workflow Caveat

The persistent registry layer and endpoints are in place, but source-specific extraction depth and production background workers still need hardening to hit industrial coverage targets.
