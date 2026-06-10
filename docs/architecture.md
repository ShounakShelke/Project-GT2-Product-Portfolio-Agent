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

## Current Platform State

- 34 OEMs are configured and discoverable through registry crawl seeds.
- Volvo, Scania, and Tata are verified fallback/demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz have official evidence bootstrap sources.
- All query reports include `oemCoverage` and `retrievalDiagnostics`.
- Admin endpoints expose coverage, discovery status, ingestion schedule, ingestion runner, discovery plan, and retrieval diagnostics.
- The frontend has a three-panel workspace: `draf-system.log`, chatbot, and Portfolio Generator.
- The Portfolio Generator calls a separate DOCX endpoint and does not post generated prompts into the chatbot.
- Vahan Dashboard is included as a government source alongside official OEM evidence.
- Tavily/Firecrawl search keys and Gemini/Groq LLM keys are loaded from ignored environment files; `/health` exposes readiness booleans only.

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
