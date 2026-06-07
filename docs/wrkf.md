# DRAF Workflow And File Map

## App Workflow

```text
User enters query
  -> frontend/src/components/draf/DrafWorkstation.tsx
  -> frontend/src/lib/draf-api.ts
  -> POST /query/stream
  -> backend/app/api/routes.py
  -> backend/app/agents/research_agent.py
  -> discovery / reader / ingestion / extraction / validation / graph / retrieval / report / trust
```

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
| Knowledge graph | `backend/app/services/knowledge_graph.py` |
| Hybrid retrieval | `backend/app/retrieval/hybrid_retrieval.py` |
| Ingestion framework | `backend/app/ingestion/framework.py` |
| Ingestion runner | `backend/app/ingestion/pipeline_runner.py` |
| Ingestion scheduler | `backend/app/ingestion/scheduler.py` |
| Ingestion CLI | `backend/scripts/draf_ingestion_pipeline.py` |
| Frontend workstation | `frontend/src/components/draf/DrafWorkstation.tsx` |
| Streaming API client | `frontend/src/lib/draf-api.ts` |

## Visible Workflow Steps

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
Calculating Trust Score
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
