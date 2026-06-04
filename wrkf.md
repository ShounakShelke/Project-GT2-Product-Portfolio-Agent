# Project MAC Workflow & File Map

This file explains what each important file/folder means in the current Project MAC MVP and how the system workflow moves through the codebase.

## End-To-End Workflow

```text
User types query in frontend
  -> frontend/src/components/mac/MacWorkstation.tsx
  -> frontend/src/lib/mac-api.ts
  -> POST /query/stream on FastAPI
  -> backend/app/api/routes.py
  -> backend/app/agents/research_agent.py
  -> Query Router
  -> Planner Agent
  -> Discovery Agent
  -> Reader Agent
  -> Extraction Agent
  -> Validation Agent
  -> Storage + Vector Index
  -> Trust Engine
  -> Report Agent
  -> Stream logs/steps/report back to frontend
  -> ReportView renders final answer
```

## Root Files

| File | Meaning |
|---|---|
| `README.md` | Main project overview, features, setup, and run instructions. |
| `LICENSE` | Project license. |
| `docker-compose.yml` | Runs backend, PostgreSQL, and Qdrant together for the MVP stack. |
| `wrkf.md` | This file. Describes file structure and workflow. |
| `fsapi.md` | FastAPI endpoint reference and frontend integration contract. |

## Backend Files

### Backend Config & Runtime

| File | Meaning |
|---|---|
| `backend/pyproject.toml` | Python project metadata, dependencies, test config, and package discovery. |
| `backend/.env.example` | Example backend environment variables. |
| `backend/.gitignore` | Ignores Python cache, coverage output, local DB, and generated storage files. |
| `backend/Dockerfile` | Container image for the FastAPI backend. |
| `backend/alembic.ini` | Alembic migration configuration. |
| `backend/alembic/env.py` | Alembic environment loader using backend settings and SQLAlchemy metadata. |
| `backend/alembic/script.py.mako` | Alembic migration template. |
| `backend/alembic/versions/0001_initial.py` | Initial database migration for core knowledge tables. |

### Backend App Entry

| File | Meaning |
|---|---|
| `backend/app/main.py` | FastAPI app factory, CORS setup, startup database initialization, and route registration. |
| `backend/app/api/routes.py` | Public API endpoints: health, query, streaming query, products, manufacturers, research lookup, and sources. |

### Backend Core

| File | Meaning |
|---|---|
| `backend/app/core/config.py` | Pydantic settings for database URL, Qdrant URL, OpenAI key, live fetch flag, CORS origin, and storage root. |
| `backend/app/core/database.py` | Async SQLAlchemy engine/session setup and database initialization. |

### Backend Schemas

| File | Meaning |
|---|---|
| `backend/app/schemas/enums.py` | Shared enums for query type, source type, trust level, and verification status. |
| `backend/app/schemas/research.py` | Pydantic contracts for query requests, plans, sources, raw documents, facts, extracted products, trust data, reports, and stream events. |

### Backend Database Models

| File | Meaning |
|---|---|
| `backend/app/models/knowledge.py` | SQLAlchemy models for manufacturers, products, source pages, product attributes, extracted facts, comparisons, query history, research sessions, and trust assessments. |

### Backend Agents

| File | Meaning |
|---|---|
| `backend/app/agents/query_router.py` | Classifies user queries into product detail, comparison, list, specification, manufacturer, or research queries. |
| `backend/app/agents/planner.py` | Converts a classified query into workflow stages. |
| `backend/app/agents/discovery.py` | Finds official source URLs from the OEM seed registry and applies URL trust policy. |
| `backend/app/agents/reader.py` | Reads seeded or live official source text and writes raw text into storage. |
| `backend/app/agents/extraction.py` | Converts source documents into canonical product records using deterministic MVP extraction. |
| `backend/app/agents/validation.py` | Marks facts as verified, partial, or rejected based on source support and confidence. |
| `backend/app/agents/report_agent.py` | Builds frontend-compatible reports with summaries, specs, comparisons, recommendations, citations, and trust data. |
| `backend/app/agents/research_agent.py` | Main orchestrator. Streams logs/steps, calls every agent, stores outputs, and emits the final report. |

### Backend Services

| File | Meaning |
|---|---|
| `backend/app/services/catalog.py` | Official seeded MVP knowledge pack for Volvo, Scania, and Tata Motors. Contains source URLs, official snippets, products, and validated facts. |
| `backend/app/services/storage_service.py` | Writes raw documents, extracted product JSON, and report logs into `backend/app/storage`. |
| `backend/app/services/trust_engine.py` | Calculates trust score and trust level from evidence count, official sources, rejected fields, and partial facts. |

### Backend Persistence & Retrieval

| File | Meaning |
|---|---|
| `backend/app/repositories/knowledge_repository.py` | Persists research reports, manufacturers, products, source pages, and trust assessments. |
| `backend/app/vector/vector_service.py` | Deterministic local vector interface for indexing/searching official text; designed to be swapped with Qdrant/OpenAI embeddings. |

### Backend Storage

| Folder | Meaning |
|---|---|
| `backend/app/storage/raw/` | Runtime raw source text output. |
| `backend/app/storage/extracted/` | Runtime extracted product JSON output. |
| `backend/app/storage/logs/` | Runtime report/session JSON output. |
| `.gitkeep` files | Keep empty storage folders in git while ignoring generated content. |

### Backend Tests

| File | Meaning |
|---|---|
| `backend/tests/test_api.py` | Tests health, report generation, and all required demo queries. |
| `backend/tests/test_query_router.py` | Tests query classification. |
| `backend/tests/test_discovery.py` | Tests official source discovery. |
| `backend/tests/test_trust_engine.py` | Tests trust scoring from validated evidence. |

### Backend Docs

| File | Meaning |
|---|---|
| `backend/docs/architecture.md` | System architecture, agent flow, database design, retrieval flow, and sequence diagram. |
| `backend/docs/demo.md` | Demo queries, expected outputs, presentation flow, and judge checklist. |
| `backend/docs/runguide.md` | Docker/local run guide, test commands, troubleshooting. |
| `backend/docs/research.md` | OEM discovery, extraction, validation, RAG, and expansion strategy. |
| `backend/docs/informatics.md` | Design rationale, tradeoffs, scalability, and why this differs from a scraper. |

### Generated Backend Metadata

| Folder | Meaning |
|---|---|
| `backend/project_mac_backend.egg-info/` | Generated Python package metadata from editable install. It is not part of the application logic. |

## Frontend Files

### Frontend Config & Entry

| File | Meaning |
|---|---|
| `frontend/package.json` | Frontend dependencies and scripts. |
| `frontend/package-lock.json` | Locked npm dependency graph. |
| `frontend/vite.config.ts` | Vite/TanStack Start config. |
| `frontend/tsconfig.json` | TypeScript config. |
| `frontend/eslint.config.js` | ESLint config. |
| `frontend/components.json` | UI component tooling/config metadata. |
| `frontend/src/start.ts` | TanStack Start client/server startup integration. |
| `frontend/src/server.ts` | SSR/server wrapper. |
| `frontend/src/router.tsx` | Router setup. |
| `frontend/src/routeTree.gen.ts` | Generated TanStack route tree. |
| `frontend/src/styles.css` | Global Tailwind theme, fixed black/white app styling, font settings, and animations. |

### Frontend Routes

| File | Meaning |
|---|---|
| `frontend/src/routes/__root.tsx` | Root layout, providers, error boundary, and document shell. |
| `frontend/src/routes/index.tsx` | Home route metadata and renders the Project MAC workstation. |
| `frontend/src/routes/README.md` | TanStack route guidance from the starter. |

### Frontend API Integration

| File | Meaning |
|---|---|
| `frontend/src/lib/mac-api.ts` | Frontend API client for `POST /query/stream`. Parses NDJSON stream events into logs, workflow steps, reports, and errors. |
| `frontend/src/lib/utils.ts` | Shared UI utility helpers. |
| `frontend/src/lib/config.server.ts` | Server-side config helper. |
| `frontend/src/lib/error-capture.ts` | Error capture helper. |
| `frontend/src/lib/error-page.ts` | Error page helper. |
| `frontend/src/lib/lovable-error-reporting.ts` | Lovable error reporting integration. |
| `frontend/src/lib/api/example.functions.ts` | Starter example API function file; not used by Project MAC workflow. |

### Frontend MAC Components

| File | Meaning |
|---|---|
| `frontend/src/components/mac/MacWorkstation.tsx` | Main UI shell. Handles chat input, streaming API calls, message state, backend logs, workflow step state, error display, and report rendering. |
| `frontend/src/components/mac/AgentTerminal.tsx` | Left panel that renders backend streamed log events. |
| `frontend/src/components/mac/WorkflowPanel.tsx` | Right panel that renders research pipeline progress. |
| `frontend/src/components/mac/ReportView.tsx` | Renders final backend report and export buttons for Markdown, JSON, and PDF print. |
| `frontend/src/components/mac/TrustBadge.tsx` | Renders trust score, trust badge, evidence count, official source count, and cross-verification. |
| `frontend/src/components/mac/Section.tsx` | Collapsible report section component. |
| `frontend/src/components/mac/MacCrestLogo.tsx` | Custom MAC logo SVG component. |

### Frontend UI Library

| Folder | Meaning |
|---|---|
| `frontend/src/components/ui/` | Reusable Radix/shadcn-style UI primitives generated by the frontend starter. Most are not directly part of Project MAC workflow but remain available for future UI work. |

### Frontend Hooks

| File | Meaning |
|---|---|
| `frontend/src/hooks/use-mobile.tsx` | Responsive/mobile detection hook. |

## Current MVP Behavior

- The frontend uses backend-generated data through FastAPI streaming.
- The main connected endpoint is `POST /query/stream`.
- Required demo queries are served by the backend using official seeded source packs.
- Live fetching can be enabled with `ENABLE_LIVE_FETCH=true`.
- OpenAI is optional; deterministic extraction is the default fallback.
- PostgreSQL and Qdrant are represented in Docker/runtime architecture, while the local demo can still run with SQLite and deterministic vectors.
