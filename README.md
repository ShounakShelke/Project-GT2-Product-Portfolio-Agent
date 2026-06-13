# DRAF

DRAF means **Deep Research Agent Flow**. It is a commercial-vehicle product intelligence platform for discovering, validating, storing, retrieving, explaining, comparing, and reporting OEM product intelligence.

## Current Status

- DRAF is now moving from request-time research toward a **registry-first persistent intelligence platform**.
- Chatbot and Portfolio Generator are wired around a shared `ProductRegistryService` so validated products can be reused instead of rediscovered separately.
- The Portfolio Generator supports grouped catalogue preview through `POST /portfolio/preview` and downloadable DOCX through `POST /portfolio/docx`.
- Portfolio reports use fixed business-facing columns: Image, Name, Application, Price, Payload, GVW, Passengers, Range.
- Portfolio source display is being tightened to show only Tier 1 and Tier 2 sources, while lower-tier evidence remains internal enrichment.
- Phase-3 SQLite models have been added additively for OEMs, product variants, product facts, product sources, product images, categories, upcoming models, source conflicts, admin reviews, ingestion jobs, and portfolio report snapshots.
- Navigation/menu pollution guards reject text such as About Us, Contact Us, Media Center, News, Investor Relations, Careers, CSR, Press Release, and View More menus before storage.
- The Daimler/BharatBenz parity bug is addressed at the registry level: family rows such as BharatBenz MDT, HDT R, HDT RT, HDT C, HDT T, and Bus Chassis Family are valid portfolio rows.
- Gemini Vision, Google CSE, Tavily, Firecrawl, Gemini, and Groq remain provider-gated through environment variables.
- Full enterprise targets such as high-coverage live extraction for all 34 OEMs, image coverage above 90%, payload coverage above 90%, production dashboards, and manual review UI remain roadmap/KPI work.

## Run

```text
run-draf.bat
```

Default URLs:

```text
Backend:  http://127.0.0.1:8000
Frontend: http://127.0.0.1:5173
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
GET  /admin/ingestion-jobs
POST /admin/run-ingestion?oem=Ashok Leyland
GET  /admin/review-queue
POST /admin/review-queue/{id}
GET  /admin/observability
GET  /admin/retrieval-diagnostics?query=...
```

## Provider Environment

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

`/health` reports configured/not-configured provider readiness only. It never returns secrets.

## Storage

Default SQLite database:

```text
backend/draf_local.db
```

Durable layers now include raw source files, parsed content blocks, structured facts, product registry projections, product images, source conflicts, admin reviews, ingestion jobs, portfolio report snapshots, vector retrieval units, and graph relationships.

## Evidence Policy

- Tier 1: official OEM product pages, PDFs, brochures, catalogs, media centers.
- Tier 2: Vahan, MoRTH, ICAT, ARAI, government tenders/procurement records.
- Tier 3: Cardekho Trucks, Truck Junction, 91Trucks, TrucksBuses, Commercial Vehicle India, Mobility Outlook.
- Tier 4: authorized dealers, distributors, fleet catalogues, procurement documents.
- Tier 5: Gemini inference as an internal reasoning layer only.

Generic news, marketplace navigation, workshops, old launches, and generic ARAI text must not be used as product specifications.

## Verification

Fast verification is preferred while the long API parity tests are optimized:

```powershell
python -m compileall backend\app -q
python -m pytest backend\tests\test_portfolio_intelligence.py -q
```

Full verification remains:

```powershell
cd backend
python -m pytest

cd ..\frontend
npm run build
```

## Documentation

- `agent.md`
- `docs/architecture.md`
- `docs/agent_architecture.md`
- `docs/fsapi.md`
- `docs/runguide.md`
- `docs/wrkf.md`
- `docs/demo.md`
- `docs/DRAF_PROJECT_PROGRESS_REPORT.md`
- `docs/DRAF_CHANGELOG_SUMMARY.md`
- `CHANGELOG.md`
