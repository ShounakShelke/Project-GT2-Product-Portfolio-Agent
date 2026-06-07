# DRAF Workflow And File Map

## App Workflow

```text
User enters query
  -> frontend/src/components/draf/DrafWorkstation.tsx
  -> frontend/src/lib/draf-api.ts
  -> POST /query/stream
  -> backend/app/api/routes.py
  -> backend/app/agents/research_agent.py
  -> ingestion / extraction / validation / graph / retrieval / report / trust
```

## Important Runtime Files

| Area | Path |
|---|---|
| OEM registry | `backend/app/config/oem_registry.json` |
| Query orchestration | `backend/app/agents/research_agent.py` |
| Seed knowledge fallback | `backend/app/services/catalog.py` |
| Knowledge graph | `backend/app/services/knowledge_graph.py` |
| Hybrid retrieval | `backend/app/retrieval/hybrid_retrieval.py` |
| Ingestion framework | `backend/app/ingestion/framework.py` |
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
