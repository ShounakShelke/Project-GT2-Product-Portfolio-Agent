# Project MAC26i Workflow and File Map

## App Workflow

```text
User enters query
  -> frontend/src/components/mac/MacWorkstation.tsx
  -> frontend/src/lib/mac-api.ts
  -> POST /query/stream
  -> backend/app/api/routes.py
  -> backend/app/agents/research_agent.py
  -> QueryRouter
  -> PlannerAgent
  -> SourceDiscoveryService
  -> WebReader/PDFReader
  -> ExtractionAgent
  -> FactValidator
  -> TrustEngine
  -> ReportAgent
  -> streamed logs, steps, report
  -> ReportView renders Answer, Sources, Trustability
```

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
Generating Answer
Calculating Trust Score
Research Complete
```

The backend intentionally pauses between stages so the PitBox workflow and terminal animate clearly.

## Root Files

| File | Purpose |
|---|---|
| `README.md` | Main overview and current project status. |
| `run-mac26i.bat` | One-click Windows launcher for backend and frontend. |
| `docker-compose.yml` | Backend/Postgres/Qdrant runtime stack. |
| `architecture.md` | Runtime and RAG architecture. |
| `research.md` | Scraping, parsing, extraction, and retrieval strategy. |
| `demo.md` | Demo queries and evaluator checklist. |
| `runguide.md` | Run/test/troubleshooting commands. |
| `fsapi.md` | API contracts. |
| `informatics.md` | Design rationale. |
| `wrkf.md` | This file. |

## Backend Core

| File | Purpose |
|---|---|
| `backend/app/main.py` | FastAPI app setup, CORS, startup DB initialization. |
| `backend/app/api/routes.py` | API endpoints. |
| `backend/app/core/config.py` | Settings and environment variables. |
| `backend/app/core/database.py` | Async SQLAlchemy engine/session. |
| `backend/app/models/knowledge.py` | App persistence models. |
| `backend/app/schemas/research.py` | API/report/source/trust Pydantic schemas. |

## Backend Agents

| File | Purpose |
|---|---|
| `backend/app/agents/query_router.py` | Classifies query type and marks unrelated queries out of scope. |
| `backend/app/agents/planner.py` | Provides workflow stages. |
| `backend/app/agents/discovery.py` | Finds official sources from the seeded registry. |
| `backend/app/agents/reader.py` | Reads seeded/live source content. |
| `backend/app/agents/extraction.py` | Converts documents into product records. |
| `backend/app/agents/validation.py` | Applies verification status. |
| `backend/app/agents/report_agent.py` | Grounded dynamic answer generation with analyst-style reasoning, short/long formats, tables, bullets, paragraphs, and a standard missing-data sentence. |
| `backend/app/agents/research_agent.py` | Orchestrates the full pipeline and streams events. |

## Backend Services

| File | Purpose |
|---|---|
| `backend/app/services/catalog.py` | Seeded official-source product knowledge for Volvo, Scania, Tata CV. |
| `backend/app/services/trust_engine.py` | Trust score/status/badge calculation. |
| `backend/app/services/storage_service.py` | Runtime document/extraction/report storage. |
| `backend/app/repositories/knowledge_repository.py` | Persists research sessions and trust assessments. |
| `backend/app/vector/vector_service.py` | Deterministic local vector abstraction. |

## High-Accuracy RAG Files

| File | Purpose |
|---|---|
| `backend/scripts/high_accuracy_rag_pipeline.py` | Four-stage PDF-first RAG pipeline. |
| `backend/scripts/oem_rag_pipeline.py` | Earlier local OEM RAG utility kept for compatibility. |
| `backend/rag_pipeline.config.example.json` | OEM domains, seed URLs, models, and pipeline settings. |
| `backend/app/storage/high_accuracy_rag/` | Generated PDFs, parsed blocks, specs, and retrieval DB. Ignored by git. |

## High-Accuracy RAG Workflow

```text
Stage 1: Scrape official PDF files
Stage 2: Parse tables/layout blocks
Stage 3: Extract strict VehicleSpec JSON
Stage 4: Hybrid BM25 + dense retrieval with RRF
```

## Answer Generation Workflow

```text
Validated facts / retrieved context
  -> choose answer style from query intent
  -> simple fact: concise answer, usually 4-5 sentences max
  -> comparison: table-first answer
  -> technical profile: bullets or grouped specs
  -> recommendation/strategy: longer analysis when needed
  -> missing fields: That information was not found in the verified sources reviewed.
  -> append Sources and Trustability outside the answer body
```

The answer body is dynamic. It should not have an artificial maximum length for valid deep research questions, and it should not duplicate identical text blocks.

## Frontend Files

| File | Purpose |
|---|---|
| `frontend/src/components/mac/MacWorkstation.tsx` | Main chat/workstation state, streaming API, logs, workflow, scrolling. |
| `frontend/src/components/mac/AgentTerminal.tsx` | Source console. |
| `frontend/src/components/mac/WorkflowPanel.tsx` | Pipeline status panel. |
| `frontend/src/components/mac/ReportView.tsx` | Renders answer, Markdown tables, sources, exports. |
| `frontend/src/components/mac/TrustBadge.tsx` | Trustability UI. |
| `frontend/src/lib/mac-api.ts` | NDJSON streaming API client. |

## Tests

| File | Purpose |
|---|---|
| `backend/tests/test_api.py` | API, demo query, out-of-scope, and no-meta-commentary tests. |
| `backend/tests/test_query_router.py` | Query classification tests. |
| `backend/tests/test_discovery.py` | Official source discovery tests. |
| `backend/tests/test_trust_engine.py` | Trust scoring tests. |
| `backend/tests/test_high_accuracy_rag_pipeline.py` | VehicleSpec, RRF, and exact model-code retrieval tests. |

Current backend result:

```text
12 passed
```
