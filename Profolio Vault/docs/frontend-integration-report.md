# frontend-integration-report.md

**Path:** `docs\frontend-integration-report.md`

# Frontend Integration Report

Generated: 2026-07-01

## Summary

The new `frontend/` app is now wired to the FastAPI backend using the same API contracts and orchestration patterns from `frontend2/`. Mock data has been replaced with live HTTP calls for chat, portfolio, knowledge graph, settings, and test center flows.

---

## Changed Files

### New files

| File | Purpose |
|------|---------|
| `frontend/src/lib/product-portfolio-api.ts` | Central API client (fetch + Zod + streaming) |
| `frontend/src/lib/workspace-context.tsx` | Shared state: chat, portfolio, testing, logs |
| `frontend/src/lib/testing-samples.ts` | Random test scenario picker |
| `frontend/src/lib/response-formatter.ts` | Concise markdown formatting for chat answers |
| `frontend/src/vite-env.d.ts` | `VITE_DRAF_API_URL` typing |
| `run-gt2.bat` | Rebuilt one-command launcher |

### Modified files

| File | Changes |
|------|---------|
| `frontend/src/components/chat/ChatWindow.tsx` | Live streaming chat, citations, report download, ChatGPT-style empty state |
| `frontend/src/components/app-sidebar.tsx` | Agent-Chat label, removed footer/version text |
| `frontend/src/routes/__root.tsx` | `WorkspaceProvider`, updated meta titles |
| `frontend/src/routes/portfolio.tsx` | Live portfolio preview + DOCX, removed OEM list |
| `frontend/src/routes/knowledge-graph.tsx` | Neo4j browser layout, Cypher console, force graph |
| `frontend/src/routes/settings.tsx` | Service status dashboard, env info, live logs |
| `frontend/src/routes/test-center.tsx` | Real API test suite |
| `frontend/src/routes/about.tsx` | Floating architecture diagram, title cleanup |
| `frontend/src/lib/chat-store.ts` | Optional `report` field on messages |
| `frontend/package.json` | Added `react-force-graph-2d` |

### Unchanged but now unused

| File | Notes |
|------|-------|
| `frontend/src/lib/mock-data.ts` | No longer imported by routes; safe to delete later |

---

## API Mappings

| Frontend function | HTTP | Backend endpoint |
|-------------------|------|------------------|
| `getHealth()` | GET | `/health` |
| `queryResearch()` | POST | `/query` |
| `streamResearchQuery()` | POST | `/query/stream` |
| `generatePortfolioPreview()` | POST | `/portfolio/preview` |
| `generatePortfolioDocx()` | POST | `/portfolio/docx` |
| `generateTestingDocx()` | POST | `/admin/testing-docx` |
| `getRetrievalDiagnostics()` | GET | `/admin/retrieval-diagnostics?query=` |
| `getObservability()` | GET | `/admin/observability` |
| `getIngestionJobs()` | GET | `/admin/ingestion-jobs` |
| `getGraphHealth()` | GET | `/graph/health` |
| `getGraphPresets()` | GET | `/graph/cypher-presets` |
| `runCypherQuery()` | POST | `/graph/cypher` |
| `getGraphSummary()` | GET | `/graph/summary` |
| `searchGraph()` | GET | `/graph/search?q=` |
| `getGraphNeighborhood()` | GET | `/graph/neighborhood?entity=` |

**Environment variable:** `VITE_DRAF_API_URL` (default `http://127.0.0.1:8000`)

---

## UI Task Completion

| Task | Status |
|------|--------|
| FE → backend integration | Done |
| `run-gt2.bat` rebuilt | Done (port 3000, Neo4j env checks, health waits) |
| Sidebar cleanup (`Profolio · v1.0`, `Enterprise Preview`) | Done |
| Remove `Commercial Vehicle Intelligence` | Done |
| Home → Agent-Chat (route stays `/`) | Done |
| Remove suggestion chips | Done |
| Portfolio: remove OEM list, show info card | Done |
| Settings redesign (no theme toggle) | Done |
| Knowledge Graph Neo4j-style page | Done |
| Concise chat responses | Done (`response-formatter.ts`) |
| About floating architecture diagram | Done |

---

## Verification Results (2026-07-01)

Tests run against locally started backend (`uvicorn` on port 8000):

| Test | Result | Notes |
|------|--------|-------|
| Settings / Health | **PASS** | `status=ok` |
| Chat Test 1 | **PASS** | Query: "What is Tata Ace EV payload capacity?" — answer received (1555 chars) |
| Chat Test 2 | **TIMEOUT** | Comparison query exceeded 120s server timeout |
| Portfolio Test | **PASS** | Tata Motors preview returned 3 vehicles |
| Knowledge Graph / Cypher | **FAIL** | `MATCH (n) RETURN count(n)` → HTTP 500 |
| Neo4j connection | **FAIL** | `/graph/health` → `connected=false`, `/health` → `neo4j=error` |

---

## Broken / Degraded Endpoints

| Endpoint | Issue | Root cause |
|----------|-------|------------|
| `POST /graph/cypher` | HTTP 500 | Neo4j not connected in backend environment |
| `GET /graph/health` | `connected: false` | Missing or invalid `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD` |
| `POST /query` (long queries) | Timeout on comparison queries | LLM + retrieval pipeline can exceed default client timeout |

No frontend contract changes were made. These are backend/infrastructure configuration issues.

---

## Fixes Applied

1. Migrated `product-portfolio-api.ts` from `frontend2` and extended with graph helpers using `API_BASE` (no hardcoded URLs).
2. Added `WorkspaceProvider` at app root for shared chat/portfolio/testing state.
3. Added `formatConciseAnswer()` to structure responses as Summary / Recommendations / Key Facts.
4. Rebuilt Settings page with live health polling and workspace log feed.
5. Rebuilt Knowledge Graph page with preset queries, Cypher editor, results table, and force-graph visualization.
6. Rebuilt `run-gt2.bat` with venv activation, dependency install, Neo4j env validation, health waits, and browser open at `http://localhost:3000`.

---

## Remaining TODOs

1. **Configure Neo4j** in `backend/.env`:
   - `NEO4J_URI=neo4j://127.0.0.1:7687`
   - `NEO4J_USERNAME=neo4j`
   - `NEO4J_PASSWORD=<your-password>`
   - `NEO4J_DATABASE=productdetails` (if applicable)
2. **Start Neo4j** locally or via Docker before using Knowledge Graph features.
3. **Increase query timeout** for long comparison/reasoning chat queries (backend LLM latency or frontend fetch timeout).
4. **Celery worker status** is inferred via `/admin/ingestion-jobs` — no dedicated health endpoint exists; add backend probe if needed.
5. **Remove `mock-data.ts`** once confirmed no longer needed.
6. **Align `API_KEYS.md`** to use `VITE_DRAF_API_URL` instead of `VITE_BACKEND_URL`.

---

## How to Run

```bat
run-gt2.bat
```

Or manually:

```bat
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

cd frontend
set VITE_DRAF_API_URL=http://127.0.0.1:8000
npm run dev -- --host 127.0.0.1 --port 3000
```

Open: http://localhost:3000

---

## Build Status

- `npm run build` in `frontend/` — **PASS** (exit code 0)
- No linter errors on modified source files
