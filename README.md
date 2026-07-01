# Project GT2 - Product Portfolio Agent (Phase 2 - v0.2.0)

A powerful commercial vehicle product portfolio agent utilizing:
- **Chatbot-first UI** (Black & White Theme)
- **Neo4j** Knowledge Graph Integration
- **Automated Validation & Testing Scripts**

## Core Features & Capabilities

- **Neo4j-First Architecture**: DRAF uses a persistent intelligence platform centered around a Neo4j Knowledge Graph. The Chatbot and Portfolio Generator search Neo4j first using Cypher, enabling instant responses from previously discovered data.
- **Continuous Ingestion & Evolution**: The Knowledge Graph continuously improves itself. New queries trigger fallback internet searches (via `sync_company`) whose results are extracted, validated, and merged into Neo4j automatically.
- **Dynamic OEM Discovery**: The system can identify and build intelligence for any commercial vehicle manufacturer globally using NLP entity extraction.
- **Multi-Tier Recovery Pipeline**: Automatically fills in missing product dimensions (GVW, Payload, Price, Passengers) via domain-specific heuristic math (e.g. `Payload = GVW - Kerb`), cabin layout assumptions, and a centralized `TieredScraperMixin` for live searches (Tavily/Firecrawl).
- **Batched Fallback Extraction (Tier 5)**: Utilizes Gemini API inference to process entire arrays of missing product fields in a single HTTP request to significantly reduce latency and API overhead.
- **Portfolio Generation**: Supports grouped catalogue preview through `POST /portfolio/preview` and downloadable DOCX through `POST /portfolio/docx`. Portfolio reports use fixed business-facing columns: Image, Name, Category, Application, Fuel, Price, Payload, GVW, Power, Torque, Mileage, Passengers, Range, Warranty, Competitor.
- **Strict Evidence & Validation Bounds**: Enforces hard constraints via `ValidityTester` (ensuring Payload ≤ GVW) and prevents menu/navigation pollution.
- **Phase-3 Models**: SQLite functions as a Knowledge Cache storing raw crawl data, HTML, hashes, and change history, while Neo4j stores canonical relationships and specs.
- **Unified Taxonomy & Category Normalization**: Centralized `data/taxonomy/product_categories.json` normalizes inconsistent OEM vehicle categories into a unified hierarchy, mapped automatically using taxonomy aliases and attributes, allowing unified comparisons across all generated portfolios.
- **Canonical Local Intercepts**: For specific OEMs like Tata Motors CV, the `PortfolioIntelligenceService` automatically bypasses expensive web scraping when local verified canonical JSON data (`TATA_MOTORS_CV.json`) is available, enabling near-instant, perfect extraction.
- **Premium Frontend UI**: The frontend is built on React, Vite, TailwindCSS, and TanStack Query, offering a responsive Safari-style top bar, real-time System Log Panel, metrics dashboard, and architecture visualizations.
- **Automated Testing Workflow**: A one-click testing sequence (`POST /admin/testing-docx`) on the frontend simulates Commercial Vehicle queries and returns an automated verification `.docx` natively.
- **LLM/Search Integrations**: Gemini Vision, Google CSE, Tavily, Firecrawl, Gemini, and Groq are supported through environment variables.

## Run

```text
run-gt2.bat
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
