# DRAF

DRAF means **Deep Research Agent Flow**. It is a commercial-vehicle product intelligence platform for discovering, ingesting, extracting, retrieving, explaining, comparing, and recommending OEM products from verified evidence.

## Current Status

- The frontend is branded as DRAF and renders a chat-style research answer.
- The main workstation now uses the requested three-zone layout: `draf-system.log`, chatbot, and Portfolio Generator.
- Chatbot output renders an `Answer` body while source references stay in the dedicated Sources payload/panel.
- The right panel accepts an OEM name, keeps OEM input and document state fixed, and scrolls the grouped catalogue preview and column controls below.
- The Portfolio Generator calls `/portfolio/preview` for a grouped category preview and `/portfolio/docx` for the downloadable Word catalogue.
- The right panel includes DOCX column CRUD controls, and the selected columns are used when the Word report is generated.
- `draf-system.log` shows both chatbot and portfolio backend activity, with separate color groups for each workflow.
- Chatbot research can use Tavily and Firecrawl for live source discovery, then Gemini for answer synthesis with Groq fallback.
- Score-based report sections have been removed from the app and API report payload.
- Final response flow is structured Answer plus Sources; the report payload also retains findings, specs, recommendation, coverage, and diagnostics fields for portfolio/report surfaces.
- Portfolio intelligence groups products into catalogue sections such as SCV, LCV, ICV, MCV, HCV, Bus, EV, and Other.
- Portfolio DOCX output uses the fixed business-facing columns: image, name, application, price, payload, GVW, passengers, and range.
- Portfolio image retrieval supports Google CSE and Tavily candidates, with a Gemini Vision validation hook for product-specific image matching.
- Upcoming Models are filtered to future product candidates only; generic news, marketplace text, ARAI boilerplate, workshops, and old launches are rejected. When live Groq is enabled, Groq validates and rewrites upcoming product candidates before they are shown.
- The backend supports a 34-OEM registry from `backend/app/config/oem_registry.json`.
- All 34 OEMs have official crawl seed domains and appear in coverage/discovery dashboards.
- Volvo, Scania, and Tata remain verified fallback/demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz now have official evidence bootstrap sources, so portfolio analysis produces product-family evidence instead of a registry-only response.
- Portfolio fallback sources include government references and commercial vehicle sources for recovery context, but generic news is not accepted as product specification evidence.
- Query responses include `oemCoverage` and `retrievalDiagnostics`.
- Admin endpoints expose coverage, discovery status, discovery plans, ingestion schedule, ingestion runner, and retrieval diagnostics.
- Tavily, Firecrawl, Gemini, Groq, and Google CSE provider keys are read from ignored env files; `/health` reports only configured/not-configured provider readiness.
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
  -> Frontend
```

## Key API Endpoints

```text
GET  /health
POST /query
POST /query/stream
POST /portfolio/preview
POST /portfolio/docx
GET  /manufacturers
GET  /admin/oem-coverage
GET  /admin/discovery-status
GET  /admin/discovery-plan
GET  /admin/ingestion-schedule
POST /admin/run-ingestion?oem=Ashok Leyland
GET  /admin/retrieval-diagnostics?query=Analyze Ashok Leyland commercial vehicle portfolio.
```

Full API details are in `docs/fsapi.md`.

## Provider Environment

Create or maintain the ignored project-root `.env` with these variables:

```text
TAVILY_API_KEY
FIRECRAWL_API_KEY
GEMINI_API_KEY
GROQ_API_KEY
GOOGLE_CSE_API_KEY
GOOGLE_CSE_ID
GEMINI_MODEL=gemini-2.0-flash
GROQ_MODEL=llama-3.3-70b-versatile
SEARCH_PRIMARY_PROVIDER=tavily
SEARCH_SECONDARY_PROVIDER=firecrawl
LLM_PRIMARY_PROVIDER=gemini
LLM_FALLBACK_PROVIDER=groq
ENABLE_LIVE_FETCH=true
ENABLE_GEMINI_VISION_VALIDATION=false
```

`backend/app/core/config.py` reads both `.env` and `../.env`, so the one-click launcher can start the backend from `backend/` while keeping secrets in the project root.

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

## Enterprise Roadmap

DRAF now has stronger portfolio intelligence plumbing, grouped catalogue output, trust metadata, and provider hooks. The next production-grade architecture target is a continuously growing knowledge platform:

- Source-specific extractors for OEM pages, brochures, Cardekho, Truck Junction, Commercial Vehicle India, scanned PDFs, and technical spec sheets.
- Persistent fact storage for every extracted OEM, vehicle, source, field, value, confidence, timestamp, verification status, and source URL.
- Source conflict resolution with accepted/rejected values, reasons, source tier priority, recency, confidence, and evidence counts.
- Mandatory Gemini Vision validation for live image acceptance in production mode.
- Admin review queue for low-confidence inferred values, estimated prices, conflicting sources, and low-confidence image matches.
- Daily background ingestion for all 34 OEMs to discover new products, brochures, images, PDFs, and press releases.
- Enterprise observability dashboards for source, extraction, quality, performance, and failure metrics.
- Service-oriented separation of ingestion, extraction, validation, knowledge, reporting, query, and observability services.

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

Latest local run: backend `42 passed, 1 skipped`; frontend `npm run build` passed after allowing Vite/esbuild to spawn its worker.

## Key Docs

- `docs/fsapi.md`
- `docs/architecture.md`
- `docs/agent_architecture.md`
- `docs/demo.md`
- `docs/runguide.md`
- `docs/wrkf.md`
- `CHANGELOG.md`
