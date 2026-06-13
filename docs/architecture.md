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

## Current Implementation Status

- Registry-first product parity is implemented for chatbot/portfolio paths.
- BharatBenz/Daimler family rows are treated as valid portfolio rows.
- Navigation/menu pollution rejection has been added before storage.
- Source conflict and admin review persistence are scaffolded.
- Ingestion jobs and observability endpoints are present.
- Source-specific adapter registry exists as a framework.
- Upcoming model extraction has a dedicated agent facade.

## Roadmap Gaps

- Deep live extraction for every source and every OEM still needs dedicated parsers.
- Background scheduling exists conceptually, but production scheduling/worker deployment is not complete.
- Admin review UI is not complete.
- OCR/scanned-PDF extraction and production image validation need provider-backed hardening.
- Coverage targets such as payload >90%, GVW >95%, image >90% are KPIs, not guaranteed without live data and source credentials.
