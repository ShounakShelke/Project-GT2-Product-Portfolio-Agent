# DRAF Architecture

## Current Runtime Shape

```text
Query / OEM request
  -> discovery
  -> reading / PDF extraction
  -> extraction
  -> validation and menu-pollution rejection
  -> ProductRegistryService
  -> SQLite intelligence layer
  -> graph / vector retrieval
  -> chatbot, portfolio preview, DOCX, admin metrics
```

The important Phase-3 change is architectural: **the product registry is the shared knowledge layer**. Chatbot and Portfolio Generator should no longer maintain separate product inventories.

## Persistent Intelligence Layer

The SQLite-backed registry now has additive ORM support for:

- OEM records
- products and variants
- product facts and fact history
- product sources and source tiers
- product images
- product categories
- upcoming models
- source conflicts
- admin reviews
- ingestion jobs
- portfolio report snapshots

Existing legacy tables such as `manufacturers`, `products`, `source_pages`, `product_attributes`, and `extracted_facts` remain compatible.

## Portfolio Architecture

Portfolio generation is registry-first:

```text
POST /portfolio/preview or /portfolio/docx
  -> query ProductRegistryService
  -> if empty, run shared bootstrap once
  -> persist extracted products/facts/sources
  -> rebuild report from registry
  -> group catalogue by category
  -> show Tier 1 / Tier 2 sources only
```

The DOCX and preview use the same report object. DOCX output must use a professional white-background catalogue format with fixed columns only.

## Source Policy

- Tier 1: OEM product pages, PDFs, brochures, catalogs, media centers.
- Tier 2: Vahan, MoRTH, ICAT, ARAI, government tenders.
- Tier 3: Cardekho Trucks, Truck Junction, 91Trucks, TrucksBuses, Commercial Vehicle India, Mobility Outlook.
- Tier 4: authorized dealers, distributors, fleet catalogues, procurement documents.
- Tier 5: Gemini inference, never displayed as an official source.

Portfolio Sources should show Tier 1 and Tier 2 only. Lower tiers can fill gaps internally with provenance and confidence.

## Core System Capabilities

- **Registry-First Parity**: Implemented for chatbot/portfolio paths to ensure data reusability.
- **Dynamic Discovery & Recovery Pipeline**: `QueryRouter` correctly identifies unmapped/novel OEMs via NLP. Fields are dynamically recovered using the `MultiTierRecoveryPipeline` utilizing live web scraping, math heuristics, and Tier 5 LLM batch inference.
- **Strict Bounds Validation**: Implemented via `ValidityTester` to ensure `Payload ≤ GVW` and guard against mathematical anomalies.
- **Pollution Guard**: Navigation/menu pollution rejection strips noise like "About Us", "Contact", "Investor Relations".
- **Structured Models**: SQLite persistence supports source conflicts, admin reviews, ingestion jobs, and upcoming models natively.

## Roadmap Gaps

- Deep live extraction for every source and every OEM still needs dedicated parsers.
- Background scheduling exists conceptually, but production scheduling/worker deployment is not complete.
- Admin review UI is not complete.
- OCR/scanned-PDF extraction and production image validation need provider-backed hardening.
- Production UI telemetry and continuous feedback loops need implementation.

## Phase 1 Knowledge Graph Platform

Neo4j is now the product intelligence system of record for portfolio relationships. The backend keeps the SQLite registry for transactional product facts, while Neo4j stores reusable market intelligence nodes and relationships for GraphRAG, comparative analysis, and strategy recommendations.

```text
Source JSON / CSV / API / Upload
  -> IngestPipeline
  -> GraphIngestionService normalization
  -> GraphRepository MERGE upsert
  -> Neo4j product portfolio graph
  -> GraphRetriever + GraphRAG
  -> PortfolioAnalysisEngine / ComparativeIntelligenceEngine
  -> cited strategic recommendation
```

Core graph files:

- `neo4j/constraints.cypher` and `neo4j/indexes.cypher` create idempotent Neo4j 5 schema.
- `neo4j/import/product_portfolio.cypher` imports the current Tata Motors CV portfolio with MERGE-only nodes and relationships.
- `backend/app/services/graph_service.py` owns connection pooling, retry handling, query caching, transactions, and error logging.
- `backend/app/rag/*` implements entity extraction, Cypher planning, graph traversal, hybrid context building, and explainable paths.
- `backend/app/pipelines/*` implements incremental sync, change detection, relationship refresh, scheduling hooks, and failed ingestion recovery.

Deployment notes:

- Development default is local Neo4j Desktop: `neo4j://127.0.0.1:7687`, database `productdetails`.
- AuraDB can be used by setting `NEO4J_URI=neo4j+s://...`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, and `NEO4J_DATABASE` in `.env`.
- Do not commit real Neo4j passwords. Keep secrets in local `.env` or deployment secret storage.
- APOC is not required for Phase 1; all schema and ingestion Cypher uses standard Neo4j 5 syntax.

Final deployment checklist:

- Confirm target Neo4j environment: local Desktop or AuraDB.
- Confirm database exists and user can create constraints/indexes.
- Install Python dependency `neo4j>=5.25.0` in the backend environment.
- Load schema with `neo4j/schema.cypher`, then run `neo4j/import/product_portfolio.cypher`.
- Provide market-share and sales/registration data if share trends and revenue mapping must be quantitative instead of proxy-based.
- Provide competitor source files if the competitor dashboard should benchmark beyond the current internal portfolio baseline.
