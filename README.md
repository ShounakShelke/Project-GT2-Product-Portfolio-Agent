# DRAF

DRAF means **Deep Research Agent Flow**. It is a commercial-vehicle product intelligence platform for discovering, ingesting, extracting, retrieving, explaining, comparing, and recommending OEM products from verified evidence.

## Current Status

- The frontend is branded as DRAF and renders a chat-style research answer.
- Final response flow is Answer, Research Insights, Sources, Trustability.
- The backend supports a 34-OEM registry from `backend/app/config/oem_registry.json`.
- All 34 OEMs have official crawl seed domains and appear in coverage/discovery dashboards.
- Volvo, Scania, and Tata remain verified fallback/demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz now have official evidence bootstrap sources, so portfolio analysis produces product-family evidence instead of a registry-only response.
- Query responses include `oemCoverage` and `retrievalDiagnostics`.
- Admin endpoints expose coverage, discovery status, discovery plans, ingestion schedule, ingestion runner, and retrieval diagnostics.
- `catalog.py` is fallback demo data only; platform growth is through source documents, SQLite, vector retrieval, and the knowledge graph.

## One-Click Run

```text
run-draf.bat
```

Default URLs:

```text
Backend:  http://127.0.0.1:8000
Frontend: http://127.0.0.1:5173
```

## Core Runtime Flow

```text
User Query
  -> Query Router
  -> Research Planner
  -> Discovery Agent
  -> Reader / PDF Agent
  -> Ingestion Framework
  -> Extraction Agent
  -> Validation Agent
  -> Knowledge Graph
  -> Hybrid Retrieval
  -> Report Agent
  -> Trust Engine
  -> Frontend
```

## Key API Endpoints

```text
GET  /health
POST /query
POST /query/stream
GET  /manufacturers
GET  /admin/oem-coverage
GET  /admin/discovery-status
GET  /admin/discovery-plan
GET  /admin/ingestion-schedule
POST /admin/run-ingestion?oem=Ashok Leyland
GET  /admin/retrieval-diagnostics?query=Analyze Ashok Leyland commercial vehicle portfolio.
```

Full API details are in `docs/fsapi.md`.

## Storage

Default app database:

```text
backend/draf_local.db
```

Layered storage:

- raw JSON/source files
- ingestion records
- structured facts and research sessions in SQLite
- local vector units for semantic retrieval
- graph entities and relationships
- generated research logs

Generated runtime storage and databases are ignored by git.

## OEM Registry

The 34 required OEMs are configured in:

```text
backend/app/config/oem_registry.json
```

Configured companies:

```text
ALTIGREEN
ARRIVAL
ASHOK LEYLAND LIMITED
ASHWA MOBILITY
ATUL AUTO
BLUE ENERGY MOTORS
DAF TRUCKS
DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD
EINRIDE
EKA MOBILITY
EULER MOTORS PVT LTD
FORCE MOTORS LIMITED
GREENPOWER MOTOR
ISUZU INDIA
JBM AUTO LIMITED
KINETIC GREEN
LION ELECTRIC
MONTRA ELECTRIC
NIKOLA
OLECTRA GREENTECH LIMITED
OMEGA SEIKI MOBILITY
PIAGGIO VEHICLES INDIA
PROTERRA
SCANIA INDIA
SML ISUZU LIMITED
STROM MOTORS
SWITCH MOBILITY LIMITED
TATA MOTORS LIMITED CV
VAYVE MOBILITY
VE COMMERCIAL VEHICLES LIMITED
VOLTA TRUCKS
VOLVO BUSES INDIA
WARDWIZARD INNOVATIONS
XOS TRUCKS
```

## Verification

Current verified checks:

```powershell
cd backend
pytest tests -q

cd ..\frontend
npm run build
```

Latest local run: backend `27 passed`; frontend build passed after allowing Vite/esbuild to spawn its worker.

## Key Docs

- `docs/fsapi.md`
- `docs/architecture.md`
- `docs/agent_architecture.md`
- `docs/ingestion_pipeline.md`
- `docs/retrieval_architecture.md`
- `docs/knowledge_graph.md`
- `docs/trust_engine.md`
- `docs/evaluation.md`
- `docs/demo.md`
- `docs/runguide.md`
