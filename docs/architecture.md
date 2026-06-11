# DRAF Architecture

DRAF is a product intelligence research platform, not a fixed lookup demo.

## Runtime Flow

```text
User Query
  -> Query Router
  -> Research Planner
  -> Discovery Agent
  -> Reader Agent / PDF Agent
  -> Ingestion Framework
  -> Extraction Agent
  -> Validation Agent
  -> Knowledge Graph
  -> Hybrid Retrieval Layer
  -> Report Agent
  -> Frontend
```

Portfolio generation has a separate intelligence flow:

```text
OEM Name
  -> PortfolioIntelligenceService
  -> tiered source recovery
  -> reader / PDF reader
  -> extraction and missing-field recovery
  -> trust scoring
  -> grouped PortfolioReport JSON
  -> Portfolio preview UI and DOCX builder
```

## Current Platform State

- 34 OEMs are configured and discoverable through registry crawl seeds.
- Volvo, Scania, and Tata are verified fallback/demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz have official evidence bootstrap sources.
- All query reports include `oemCoverage` and `retrievalDiagnostics`.
- Admin endpoints expose coverage, discovery status, ingestion schedule, ingestion runner, discovery plan, and retrieval diagnostics.
- The frontend has a three-panel workspace: `draf-system.log`, chatbot, and Portfolio Generator.
- The Portfolio Generator calls `/portfolio/preview` for grouped category data and `/portfolio/docx` for the downloadable catalogue.
- The Portfolio Generator keeps OEM input and document state fixed while preview and column controls scroll.
- Portfolio reports group vehicles by SCV, LCV, ICV, MCV, HCV, Bus, EV, and Other.
- Portfolio intelligence uses a tiered source/trust model across official, government, commercial vehicle, dealer/distributor, and LLM-assisted recovery layers.
- Google CSE image search and Tavily image candidates feed image discovery; Gemini Vision validation is available as a product-image acceptance hook.
- Groq can validate and clean Upcoming Models so generic news, marketplace text, workshops, and old launches do not appear as future products.
- Tavily/Firecrawl search keys and Gemini/Groq/Google CSE keys are loaded from ignored environment files; `/health` exposes readiness booleans only.

## Runtime Agents

| Agent | Current Role |
|---|---|
| Query Router | Detects query type, products, model codes, configured OEMs, procurement intent, fleet planning, portfolio, strategy, and market intent. |
| Planner Agent | Produces visible workflow steps and adds procurement/fleet/strategy stages when needed. |
| Discovery Agent | Finds verified seed sources and official registry evidence sources for configured OEMs. |
| Reader/PDF Agents | Normalize HTML/PDF source text into raw documents. |
| Ingestion Framework | Creates ingestion records, parsed blocks, retrieval units, and change-detection records. |
| Extraction Agent | Extracts seed products and document-derived product families from official evidence. |
| Validation Agent | Marks facts as verified, partial, or rejected. |
| Knowledge Graph | Builds OEM, vehicle, use-case, powertrain, range, charging, payload, and segment relationships. |
| Hybrid Retrieval | Combines structured, exact, graph, and vector retrieval. |
| Report Agent | Generates structured research answers, portfolio summaries, source-backed specs, and recommendations. |
| Portfolio DOCX Builder | Generates downloadable Word portfolio reports with the fixed business-facing columns: image, name, application, price, payload, GVW, passengers, and range. |
| Portfolio Intelligence Service | Builds grouped portfolio preview data, source trust metadata, upcoming-model candidates, and DOCX input. |
| Image Intelligence Service | Parses Google CSE/Tavily image candidates, YouTube thumbnails, and Gemini Vision validation results. |

## Durable Layers

```text
Raw Source Storage
Parsed Content Blocks
Structured Facts
Retrieval Units
Vector Index
Knowledge Graph
Research Reports
Portfolio DOCX Reports
```

## Databases And Storage

Default app DB:

```text
backend/draf_local.db
```

Runtime artifacts are stored under:

```text
backend/app/storage/
```

`catalog.py` remains fallback demo data only. The primary long-term architecture is source-driven ingestion into structured storage, retrieval units, and graph relationships.

## Product Evidence Policy

Product specifications should come from trusted product evidence only:

- Tier 1: official OEM product pages, brochures, media centers, catalogues, spec sheets, and press/product pages.
- Tier 2: government and homologation sources such as Vahan, MoRTH, ICAT, ARAI, tenders, procurement records, and purchase records.
- Tier 3: commercial vehicle sources such as Trucks Cardekho, Truck Junction, 91Trucks, TrucksBuses, Commercial Vehicle India, Mobility Outlook, and EV Reporter.
- Tier 4: authorized dealer, distributor, fleet procurement, and commercial ecosystem documents.
- Tier 5: LLM-assisted recovery only after evidence gathering is complete; it is reasoning metadata, not a source.

Do not use generic news articles, generic EV articles, generic ARAI references, workshops, industry commentary, or marketplace navigation text as product specifications.

## Enterprise Target Architecture

The production target is to move beyond request-time research into independent services:

| Service | Target Role |
|---|---|
| Ingestion Service | Continuously discovers OEM pages, PDFs, brochures, images, press releases, tenders, dealer pages, and commercial vehicle listings. |
| Extraction Service | Runs source-specific extractors for OEMs, Cardekho, Truck Junction, Commercial Vehicle India, brochures, scanned PDFs, and technical spec sheets. |
| Validation Service | Verifies facts, validates images, detects conflicts, resolves accepted/rejected values, and creates admin review tasks. |
| Knowledge Service | Persists structured facts, source provenance, graph relationships, embeddings, and reconciliation history. |
| Reporting Service | Generates portfolio, comparison, OEM intelligence, and procurement reports from the knowledge base. |
| Query Service | Answers questions from structured knowledge, graph retrieval, vector retrieval, and deep research agents. |
| Observability Service | Tracks source, extraction, quality, performance, and failure metrics. |

## Current Limitations

- Source-specific extractors for every OEM and commercial source are planned, not fully implemented.
- Persistent fact conflict resolution and admin review queues are planned, not fully implemented.
- Background ingestion schedules exist, but the platform still relies heavily on request-time extraction for the current application flow.
- Enterprise dashboards for extraction quality, conflict counts, latency, OCR failures, image failures, and LLM failures are roadmap work.
