# Architecture

## System Flow

```mermaid
sequenceDiagram
  participant U as User
  participant F as Frontend
  participant A as FastAPI
  participant R as Query Router
  participant P as Planner
  participant D as Discovery
  participant RD as Reader
  participant E as Extraction
  participant V as Validation
  participant S as Storage
  participant T as Trust Engine

  U->>F: Query
  F->>A: POST /query/stream
  A->>R: classify
  R->>P: query type/entities
  P->>D: workflow
  D->>RD: official sources
  RD->>E: raw content
  E->>V: canonical facts
  V->>S: verified facts
  V->>T: evidence counts
  T->>A: trust score
  A->>F: logs, steps, report
```

## Agent Architecture

- Query Router classifies intent and extracts known products/manufacturers.
- Planner selects the workflow path.
- Discovery Agent uses official OEM registries and source policy.
- Reader Agent reads seeded or live HTML/PDF content.
- Extraction Agent converts content into canonical product facts.
- Validation Agent rejects unsupported values and attaches evidence.
- Report Agent generates frontend-compatible reports.
- Trust Engine scores confidence from evidence, official source count, missing fields, and conflicts.

## Database Design

The SQLAlchemy model includes `manufacturers`, `products`, `source_pages`, `product_attributes`, `extracted_facts`, `comparisons`, `query_history`, `research_sessions`, and `trust_assessments`.

## Retrieval Flow

Raw official text is indexed through `VectorService`. The MVP uses deterministic local vectors so demos run without API keys; the interface is ready for Qdrant/OpenAI embeddings.
