# Architecture

## Runtime App Flow

```mermaid
sequenceDiagram
  participant U as User
  participant F as React Workstation
  participant A as FastAPI
  participant R as Query Router
  participant P as Planner
  participant D as Discovery
  participant RD as Reader
  participant E as Extraction
  participant V as Validation
  participant T as Trust Engine
  participant G as Report Agent

  U->>F: Ask question
  F->>A: POST /query/stream
  A->>R: classify query and scope
  R->>P: create workflow
  P->>D: discover official sources
  D->>RD: read source text
  RD->>E: extract product facts
  E->>V: validate facts
  V->>T: calculate trust
  T->>G: trust data
  G->>A: answer, sources, trustability
  A->>F: stream logs, steps, final report
```

## Runtime Agents

- `QueryRouter`: classifies query type and detects products/manufacturers. It also marks unrelated questions as `out_of_scope`.
- `PlannerAgent`: returns the visible workflow stages.
- `SourceDiscoveryService`: selects official source records from the current catalog.
- `WebReader` / `PDFReader`: reads seeded source text or optional live HTTP content.
- `ExtractionAgent`: maps source documents to canonical product records.
- `FactValidator`: marks each fact as verified, partial, or rejected.
- `TrustEngine`: computes score, status, badge, missing information, and conflict count.
- `ReportAgent`: creates grounded dynamic answers with analyst-style reasoning and the standard missing-data sentence for unavailable values.

## Output Contract

The frontend renders:

```text
1. Answer
2. Sources
3. Trustability
```

The outer sections are stable, but the content inside `1. Answer` is dynamic.

Rules:

- Short factual answers can be 4-5 sentences or less.
- Deep research answers can be much longer.
- Tables, bullets, paragraphs, and mixed layouts are allowed.
- Comparisons should prefer Markdown tables.
- Single-product answers may use bullets, paragraphs, or grouped sections.
- Missing values: `That information was not found in the verified sources reviewed.`
- Out-of-scope answers: `That information was not found in the verified sources reviewed.`
- Sources and trustability stay outside the generated answer body.
- The answer should not include repetitive duplicated blocks.

## Databases

### App DB

```text
backend/mac_local.db
```

SQLite fallback database used by FastAPI/SQLAlchemy.

Tables:

- manufacturers
- products
- source_pages
- product_attributes
- extracted_facts
- comparisons
- query_history
- research_sessions
- trust_assessments

### High-Accuracy RAG DB

```text
backend/app/storage/high_accuracy_rag/oem_truck_specs.db
```

SQLite database used by the new scraping/RAG pipeline.

Tables:

- documents
- parsed_blocks
- vehicle_specs
- retrieval_units

## High-Accuracy RAG Flow

```mermaid
flowchart TD
  A["Official OEM domains"] --> B["Stage 1: PDF discovery and download"]
  B --> C["Local PDF storage"]
  C --> D["Stage 2: hi_res / layout table parsing"]
  D --> E["Parsed blocks with table structure"]
  E --> F["Stage 3: VehicleSpec JSON extraction"]
  F --> G["SQLite clean spec records"]
  G --> H["Stage 4: BM25 keyword retrieval"]
  G --> I["Stage 4: dense vector retrieval"]
  H --> J["RRF fusion"]
  I --> J
  J --> K["Answer from retrieved structured data"]
```

## High-Accuracy RAG Design Choices

- PDF-first discovery avoids shallow landing-page omissions.
- `unstructured[pdf]` hi-res parsing is used when installed.
- PyMuPDF layout parsing is the fallback.
- Strict `VehicleSpec` Pydantic schema stores clean JSON before retrieval.
- BM25 catches exact model codes like `E.55S` and `45R`.
- Dense retrieval catches semantic questions.
- Reciprocal Rank Fusion combines both rankings.
