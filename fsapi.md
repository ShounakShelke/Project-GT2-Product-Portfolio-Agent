# FastAPI API Contract

This file lists the backend APIs, their purpose, whether the frontend currently connects to them, and the expected input/output shapes.

Base URL used by the frontend:

```text
VITE_MAC_API_URL or http://127.0.0.1:8000
```

Frontend API client:

```text
frontend/src/lib/mac-api.ts
```

Backend route file:

```text
backend/app/api/routes.py
```

## APIs Connected To Frontend

### `POST /query/stream`

**Frontend usage:** currently connected.

**Used by:** `MacWorkstation.tsx` through `streamResearchQuery()` in `frontend/src/lib/mac-api.ts`.

**Function/work:**

- Receives the user chat query.
- Starts the backend research agent.
- Streams live terminal logs.
- Streams workflow step updates.
- Streams the final report.
- Streams user-safe errors if the backend pipeline fails.

**Request input:**

```json
{
  "query": "Compare Volvo FM Electric and Scania 45R Electric"
}
```

**Response type:**

```text
application/x-ndjson
```

Each line is one JSON event.

**Stream event: log**

Purpose: append a terminal line in `AgentTerminal`.

```json
{
  "type": "log",
  "payload": {
    "ts": "01:44:08",
    "msg": "Query classified as PRODUCT_COMPARISON",
    "kind": "ok"
  }
}
```

Allowed `kind` values:

```text
info | ok | warn
```

**Stream event: step**

Purpose: update the active workflow step in `WorkflowPanel`.

```json
{
  "type": "step",
  "payload": {
    "activeStep": 3
  }
}
```

`activeStep` is a numeric index matching frontend workflow order.

**Stream event: report**

Purpose: render the final answer in `ReportView`.

```json
{
  "type": "report",
  "payload": {
    "query": "Compare Volvo FM Electric and Scania 45R Electric",
    "executiveSummary": "Official-source-backed summary...",
    "keyFindings": [
      {
        "label": "Source Policy",
        "a": "Official OEM sources only"
      }
    ],
    "specs": [
      {
        "label": "Powertrain",
        "a": "Battery electric",
        "b": "Battery electric"
      }
    ],
    "comparisonHeaders": [
      "Volvo FM Electric",
      "Scania 45R Electric"
    ],
    "advantages": [
      {
        "entity": "Volvo FM Electric",
        "points": ["Electric driveline"]
      }
    ],
    "disadvantages": [
      {
        "entity": "Volvo FM Electric",
        "points": ["Range needs an official configuration source"]
      }
    ],
    "recommendation": "Recommendation text...",
    "sources": [
      {
        "title": "Volvo Trucks - Volvo FM Electric",
        "url": "https://www.volvotrucks.com/en-en/trucks/electric/volvo-fm-electric.html",
        "official": true,
        "snippet": "Official source snippet...",
        "accessedAt": "2026-06-05",
        "confidence": 96,
        "type": "Web"
      }
    ],
    "trust": {
      "score": 81,
      "evidenceCount": 19,
      "officialSources": 2,
      "crossVerification": "Partial",
      "level": "PARTIALLY_TRUSTED"
    },
    "researchId": "uuid"
  }
}
```

**Stream event: error**

Purpose: show an error box in the chat/report area.

```json
{
  "type": "error",
  "payload": {
    "message": "Backend request failed with status 500"
  }
}
```

## APIs Available For Frontend Expansion

These endpoints exist in the backend and can be connected to frontend panels later.

### `GET /health`

**Frontend usage:** not currently connected.

**Function/work:**

- Checks backend readiness.
- Reports database/vector readiness in demo-friendly form.
- Useful for adding a frontend backend-status indicator.

**Request input:** none.

**Output:**

```json
{
  "status": "ok",
  "database": "configured",
  "vector": "deterministic-local-ready",
  "scope": [
    "Volvo Trucks",
    "Scania",
    "Tata Motors Commercial Vehicles"
  ]
}
```

### `POST /query`

**Frontend usage:** not currently connected because the UI uses streaming.

**Function/work:**

- Runs the full research pipeline.
- Returns only the final report.
- Useful for tests, non-streaming clients, or future export workers.

**Request input:**

```json
{
  "query": "Tell me everything about Tata Signa 5530.S"
}
```

**Output:**

Same `AgentReport` shape as the `report` event payload from `/query/stream`.

### `GET /products`

**Frontend usage:** not currently connected.

**Function/work:**

- Returns product records currently known in the MVP catalog.
- Can power a future product browser, autocomplete, or filter panel.

**Request input:** none.

**Output:**

```json
[
  {
    "manufacturer": "Volvo Trucks",
    "name": "Volvo FM Electric",
    "category": "Heavy-duty truck",
    "vehicleType": "Electric rigid / tractor truck",
    "powertrain": "Battery electric",
    "sourceUrl": "https://www.volvotrucks.com/en-en/trucks/electric/volvo-fm-electric.html"
  }
]
```

### `GET /manufacturers`

**Frontend usage:** not currently connected.

**Function/work:**

- Returns supported MVP OEMs.
- Can power a manufacturer filter or future OEM settings page.

**Request input:** none.

**Output:**

```json
[
  {
    "name": "Volvo Trucks",
    "official_domain": "volvotrucks.com",
    "products": [
      "Volvo FM Electric",
      "Volvo FH Electric",
      "Volvo FL Electric"
    ]
  }
]
```

### `GET /research/{research_id}`

**Frontend usage:** not currently connected.

**Function/work:**

- Fetches a previously stored research session by ID.
- Can power report history or reloadable report URLs.

**Path input:**

```text
research_id: string
```

**Output:**

```json
{
  "id": "uuid",
  "query": "Compare Volvo FM Electric and Scania 45R Electric",
  "status": "completed",
  "report": "{ serialized report JSON }"
}
```

**Error output:**

```json
{
  "detail": "Research session not found"
}
```

with HTTP status `404`.

### `GET /sources/{product}`

**Frontend usage:** not currently connected.

**Function/work:**

- Returns official source references matching a product string.
- Can power source detail views or citation inspectors.

**Path input:**

```text
product: string
```

Example:

```text
/sources/volvo
```

**Output:**

```json
[
  {
    "title": "Volvo Trucks - Volvo FM Electric",
    "url": "https://www.volvotrucks.com/en-en/trucks/electric/volvo-fm-electric.html",
    "official": true,
    "snippet": "Volvo FM Electric is a heavy-duty electric truck...",
    "accessedAt": "2026-06-05",
    "confidence": 96,
    "type": "Web"
  }
]
```

## Frontend Report Contract

`ReportView.tsx` expects this final report shape:

```ts
interface AgentReport {
  query: string;
  executiveSummary: string;
  keyFindings: { label: string; a: string; b?: string }[];
  specs: { label: string; a: string; b?: string }[];
  comparisonHeaders?: [string, string];
  advantages: { entity: string; points: string[] }[];
  disadvantages: { entity: string; points: string[] }[];
  recommendation: string;
  sources: SourceRef[];
  trust: TrustData;
}
```

`SourceRef`:

```ts
interface SourceRef {
  title: string;
  url: string;
  official: boolean;
  snippet?: string;
  accessedAt?: string;
  confidence?: number;
  type?: "Web" | "PDF" | "API";
}
```

`TrustData`:

```ts
interface TrustData {
  score: number;
  evidenceCount: number;
  officialSources: number;
  crossVerification: "Passed" | "Partial" | "Failed";
}
```

## Backend Pipeline Behind `/query` And `/query/stream`

Both query endpoints run the same backend workflow:

```text
QueryRequest
  -> QueryRouter.classify()
  -> PlannerAgent.plan()
  -> SourceDiscoveryService.discover()
  -> WebReader/PDFReader.read()
  -> ExtractionAgent.extract()
  -> FactValidator.validate()
  -> StorageService.store_documents()
  -> StorageService.store_extractions()
  -> VectorService.index()
  -> TrustEngine.assess()
  -> ReportAgent.generate()
  -> KnowledgeRepository.save_research()
  -> AgentReport
```

## Required Demo Query Support

The backend tests verify that these queries return reports:

- `Tell me everything about Tata Signa 5530.S`
- `Compare Volvo FM Electric and Scania 45R Electric`
- `Show all electric trucks offered by Tata Motors`
- `Show all electric trucks offered by Volvo`
- `Show all products offered by Scania`
- `What are the key specifications of Volvo FM Electric?`
- `Compare Tata electric trucks with Volvo electric trucks`
