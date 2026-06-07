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
  -> Trust Engine
  -> Frontend
```

## Current Platform State

- 34 OEMs are configured and discoverable through registry crawl seeds.
- Volvo, Scania, and Tata are verified fallback/demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz have official evidence bootstrap sources.
- All query reports include `oemCoverage` and `retrievalDiagnostics`.
- Admin endpoints expose coverage, discovery status, ingestion schedule, ingestion runner, discovery plan, and retrieval diagnostics.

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
| Report Agent | Generates dynamic research answers with Research Insights. |
| Trust Engine | Scores answer trust using evidence count, source count, missing data, and coverage. |

## Durable Layers

```text
Raw Source Storage
Parsed Content Blocks
Structured Facts
Retrieval Units
Vector Index
Knowledge Graph
Research Reports
Trust Assessments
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
