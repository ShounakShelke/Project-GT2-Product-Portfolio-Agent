# FastAPI API Contract

Base URL:

```text
http://127.0.0.1:8000
```

Frontend uses:

```text
VITE_MAC_API_URL
```

Default:

```text
http://127.0.0.1:8000
```

## Connected Endpoint

### `POST /query/stream`

Used by:

```text
frontend/src/lib/mac-api.ts
frontend/src/components/mac/MacWorkstation.tsx
```

Request:

```json
{
  "query": "Compare Volvo FM Electric and Scania 45R Electric"
}
```

Response type:

```text
application/x-ndjson
```

Each line is one event.

### Event: log

```json
{
  "type": "log",
  "payload": {
    "ts": "18:20:10",
    "msg": "Searching official sources...",
    "kind": "info"
  }
}
```

`kind`:

```text
info | ok | warn
```

### Event: step

```json
{
  "type": "step",
  "payload": {
    "activeStep": 4
  }
}
```

### Event: report

```json
{
  "type": "report",
  "payload": {
    "query": "Compare Volvo FM Electric and Scania 45R Electric",
    "answer": "| Specification | Volvo FM Electric | Scania 45R Electric |...",
    "executiveSummary": "| Specification | Volvo FM Electric | Scania 45R Electric |...",
    "keyFindings": [],
    "specs": [],
    "comparisonHeaders": ["Volvo FM Electric", "Scania 45R Electric"],
    "advantages": [],
    "disadvantages": [],
    "recommendation": "- Recommended Model: ...",
    "sources": [],
    "trust": {},
    "researchId": "uuid"
  }
}
```

### Event: error

```json
{
  "type": "error",
  "payload": {
    "message": "Backend request failed"
  }
}
```

## Final Report Shape

```ts
interface AgentReport {
  query: string;
  answer: string;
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

`answer` is the primary display field. It is dynamic Markdown-like content.

Rules:

- Answers are at least 200 characters and at most 5 visual paragraphs or content blocks.
- Complex answers should explain facts, operational impact, fleet impact, business impact, and conclusion.
- Markdown tables, bullets, paragraphs, and mixed layouts are valid.
- Comparisons should usually be Markdown tables.
- Single vehicles can use bullets, tables, or concise prose.
- Missing values: `That information was not found in the verified sources reviewed.`
- Out-of-scope: `That information was not found in the verified sources reviewed.`
- The answer should not duplicate the same block twice.

## SourceRef

```ts
interface SourceRef {
  title: string;
  url: string;
  official: boolean;
  snippet?: string;
  accessedAt?: string;
  confidence?: number;
  type?: "Web" | "PDF" | "API";
  evidenceCount: number;
}
```

## TrustData

```ts
interface TrustData {
  score: number;
  evidenceCount: number;
  officialSources: number;
  crossVerification: "Passed" | "Partial" | "Failed";
  level: "TRUSTED" | "SOMEHOW_TRUSTED" | "NOT_TRUSTED";
  missingInformation: number;
  conflictingInformation: number;
  status: string;
  badge: "GREEN" | "ORANGE" | "RED";
}
```

## Other Endpoints

### `GET /health`

Returns backend readiness.

```json
{
  "status": "ok",
  "database": "configured",
  "vector": "deterministic-local-ready",
  "scope": ["Volvo Trucks", "Scania", "Tata Motors Commercial Vehicles"]
}
```

### `POST /query`

Non-streaming version of `/query/stream`.

Request:

```json
{
  "query": "What are the key specifications of Volvo FM Electric?"
}
```

Returns `AgentReport`.

### `GET /products`

Returns products in the seeded catalog.

### `GET /manufacturers`

Returns supported OEMs.

### `GET /research/{research_id}`

Returns a stored research session.

### `GET /sources/{product}`

Returns source references matching a product string.

## Backend Workflow

```text
QueryRequest
  -> QueryRouter.classify()
  -> PlannerAgent.plan()
  -> SourceDiscoveryService.discover()
  -> WebReader/PDFReader.read()
  -> ExtractionAgent.extract()
  -> FactValidator.validate()
  -> VectorService.index()
  -> TrustEngine.assess()
  -> ReportAgent.generate()
  -> KnowledgeRepository.save_research()
  -> AgentReport
```

## Notes

- The PitBox continues across queries.
- Pipeline events are paced for clearer UI animation.
- Out-of-scope questions do not fall back to the closest OEM keyword.
- The high-accuracy RAG pipeline is a CLI pipeline, not a public HTTP endpoint yet.
