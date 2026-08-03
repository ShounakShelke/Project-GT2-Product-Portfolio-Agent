# API_REFERENCE.md

**Path:** `docs\API_REFERENCE.md`

# Profolio — API Reference

> **Base URL (local):** `http://127.0.0.1:8000`  
> **API Docs (Swagger):** `http://127.0.0.1:8000/docs`  
> **OpenAPI JSON:** `http://127.0.0.1:8000/openapi.json`  
> **Authentication:** None (local deployment). Production should add API key or JWT.  
> **Content-Type:** `application/json` for all requests unless noted.

---

## Authentication

The current build has no authentication layer — it is designed for trusted local deployment. For production:
- Add an `X-API-Key` header validated by middleware
- Or integrate OAuth2/JWT via `fastapi.security`

---

## Rate Limiting

No built-in rate limiting. Recommendation: use a reverse proxy (Nginx) to limit to 10 req/min per IP for `/query/stream`.

---

## Endpoints Overview

| # | Method | Route | Purpose |
|---|--------|-------|---------|
| 1 | GET | `/health` | System health check |
| 2 | POST | `/query` | Synchronous research query |
| 3 | POST | `/query/stream` | Streaming research query |
| 4 | GET | `/products` | List all configured products |
| 5 | GET | `/manufacturers` | List all OEMs |
| 6 | GET | `/admin/oem-coverage` | OEM coverage matrix |
| 7 | POST | `/portfolio/docx` | Generate DOCX portfolio |
| 8 | POST | `/portfolio/preview` | Preview portfolio as JSON |
| 9 | GET | `/admin/discovery-status` | Ingestion pipeline status |
| 10 | GET | `/admin/discovery-plan` | Discovery plan per OEM |
| 11 | GET | `/admin/ingestion-schedule` | Scheduled jobs |
| 12 | GET | `/admin/ingestion-jobs` | Historical ingestion jobs |
| 13 | POST | `/admin/run-ingestion` | Trigger ingestion |
| 14 | GET | `/admin/review-queue` | Human review queue |
| 15 | POST | `/admin/review-queue/{id}` | Decide on review item |
| 16 | GET | `/admin/observability` | System observability metrics |
| 17 | GET | `/admin/retrieval-diagnostics` | Query pipeline diagnostics |
| 18 | POST | `/admin/testing-docx` | Generate test results DOCX |
| 19 | GET | `/research/{research_id}` | Retrieve saved research |
| 20 | GET | `/sources/{product}` | Get sources for product |
| 21 | GET | `/graph/health` | Neo4j connection health |
| 22 | GET | `/graph/summary` | Graph schema summary |
| 23 | GET | `/graph/search` | Search graph nodes |
| 24 | GET | `/graph/neighborhood` | Entity neighborhood |
| 25 | POST | `/graph/sync` | Sync products to Neo4j |
| 26 | GET | `/graph/cypher-presets` | Preset Cypher queries |
| 27 | POST | `/graph/cypher` | Execute Cypher query |

---

## Endpoint Details

---

### 1. GET `/health`

**Purpose:** System health check — returns status of all configured providers and services.

**Response:**
```json
{
  "status": "ok",
  "database": "configured",
  "vector": "hybrid-local-ready",
  "neo4j": "connected | unconfigured | error",
  "platform": "DRAF",
  "providers": {
    "searchPrimary": "tavily",
    "searchSecondary": "firecrawl",
    "llmPrimary": "gemini",
    "llmFallback": "groq",
    "tavilyConfigured": true,
    "firecrawlConfigured": true,
    "geminiConfigured": true,
    "groqConfigured": true,
    "googleCseConfigured": false,
    "geminiVisionValidationEnabled": false
  },
  "scope": ["Tata Motors CV", "Ashok Leyland", "BharatBenz", "..."]
}
```

**Dependencies:** `GraphService`, `get_settings`, `all_oems`

---

### 2. POST `/query`

**Purpose:** Synchronous deep research query. Runs the full 16-stage pipeline and returns the complete `AgentReport` when done. For streaming use `/query/stream`.

**Request Body:**
```json
{
  "query": "What is the GVW of Tata Signa 5530.S?",
  "model_version": "Portfolio_V1",
  "max_thinking": false
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `query` | string (2–500 chars) | ✅ | Research query |
| `model_version` | string | ❌ | `"Portfolio_V1"` or `"Portfolio_V2"` |
| `max_thinking` | boolean | ❌ | Enable extended Gemini reasoning |

**Response:** Full `AgentReport` object (see Schema section below).

**Errors:**
| Code | Meaning |
|------|---------|
| 422 | Validation error (query too short/long) |
| 500 | Pipeline internal error |

---

### 3. POST `/query/stream`

**Purpose:** Streaming version of `/query`. Returns NDJSON stream of events as the pipeline progresses. Preferred for UI integration.

**Media-Type:** `application/x-ndjson`

**Request Body:** Same as `/query`.

**Stream Events (one JSON object per line):**

```jsonc
// Log event (pipeline progress message)
{"type": "log", "payload": {"ts": "14:32:01", "msg": "Analyzing query...", "kind": "info"}}
{"type": "log", "payload": {"ts": "14:32:02", "msg": "Found 12 entities in Neo4j", "kind": "ok"}}
{"type": "log", "payload": {"ts": "14:32:03", "msg": "Neo4j unavailable", "kind": "warn"}}

// Step event (active pipeline stage)
{"type": "step", "payload": {"activeStep": 3}}

// Report event (final result — last event in stream)
{"type": "report", "payload": { ...AgentReport... }}

// Error event
{"type": "error", "payload": {"message": "Pipeline failed: ..."}}
```

**Frontend Integration:**
```typescript
const res = await fetch('/query/stream', {method:'POST', body: JSON.stringify(req)});
const reader = res.body.getReader();
// read NDJSON lines and parse each JSON object
```

---

### 4. GET `/products`

**Purpose:** List all products registered in the product catalog.

**Response:**
```json
[
  {
    "manufacturer": "Tata Motors CV",
    "name": "Tata Signa 5530.S",
    "category": "Heavy Duty Truck",
    "vehicleType": "truck",
    "powertrain": "diesel",
    "sourceUrl": "https://www.tatamotors.com/..."
  }
]
```

---

### 5. GET `/manufacturers`

**Purpose:** List all OEMs in the registry with coverage metadata.

**Response:**
```json
[
  {
    "name": "Tata Motors CV",
    "country": "India",
    "officialDomain": "tatamotors.com",
    "aliases": ["Tata", "TATA", "Tata Commercial Vehicles"]
  }
]
```

---

### 6. GET `/admin/oem-coverage`

**Purpose:** Full OEM coverage matrix — shows discovery status, product counts, and data quality for every configured OEM.

**Response:**
```json
[
  {
    "oem": "Tata Motors CV",
    "registryName": "Tata Motors CV",
    "supportLevel": 5,
    "supportLabel": "Research Ready",
    "officialDomains": ["tatamotors.com"],
    "products": 47,
    "productsDiscovered": 47,
    "productsExtracted": 45,
    "pdfs": 12,
    "pdfCount": 12,
    "pagesCrawled": 38,
    "pageCount": 38,
    "factsExtracted": 1840,
    "coveragePercent": 96,
    "coverage": 96,
    "evidencePercent": 88,
    "lastCrawl": "2026-07-18T14:00:00Z",
    "nextAction": "Scheduled re-crawl"
  }
]
```

---

### 7. POST `/portfolio/docx`

**Purpose:** Generate and download a DOCX portfolio report for a specified OEM.

**Request Body:**
```json
{
  "oem": "Tata Motors CV",
  "columns": ["Image", "Name", "Application", "Price", "Payload", "GVW", "Passengers", "Range"]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `oem` | string (2–120 chars) | OEM name from registry |
| `columns` | string[] | Columns to include in report |

**Available columns:** `Image`, `Name`, `Category`, `Application`, `Fuel`, `Price`, `Payload`, `GVW`, `Power`, `Torque`, `Mileage`, `Passengers`, `Range`, `Warranty`, `Competitor`

**Response:** Binary `.docx` file download  
**Content-Type:** `application/vnd.openxmlformats-officedocument.wordprocessingml.document`

---

### 8. POST `/portfolio/preview`

**Purpose:** Preview portfolio as JSON (without generating DOCX).

**Request Body:** Same as `/portfolio/docx`.

**Response:** `PortfolioReport` JSON object with `categories`, `vehicles`, `sources`, `diagnostics`, etc.

---

### 9. GET `/admin/discovery-status`

**Response:**
```json
{
  "configuredOems": 14,
  "discoveredOems": 12,
  "ingestedOems": 10,
  "extractedOems": 9,
  "researchReadyOems": 8,
  "levels": {
    "configured": ["Force Motors"],
    "discovered": ["Tata Motors CV", "Ashok Leyland", ...],
    "ingested": [...],
    "extracted": [...],
    "researchReady": [...]
  }
}
```

---

### 10. GET `/admin/discovery-plan`

**Purpose:** Returns a prioritized discovery plan for all configured OEMs.

**Response:** Array of discovery plan objects with OEM name, priority, recommended actions.

---

### 11. GET `/admin/ingestion-schedule`

**Response:** Array of scheduled ingestion jobs (cadence, next run time, OEM).

---

### 12. GET `/admin/ingestion-jobs`

**Purpose:** Historical record of all ingestion runs.

**Response:**
```json
[
  {
    "id": "uuid",
    "oem": "Tata Motors CV",
    "cadence": "manual",
    "status": "completed",
    "sourcesDiscovered": 24,
    "sourcesProcessed": 22,
    "productsExtracted": 45,
    "failedExtractions": 2,
    "createdAt": "2026-07-18T10:00:00Z",
    "completedAt": "2026-07-18T10:08:43Z"
  }
]
```

---

### 13. POST `/admin/run-ingestion`

**Purpose:** Manually trigger the ingestion pipeline for a specific OEM (or all OEMs).

**Query Params:**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `oem` | string | ❌ | OEM name. If omitted, runs for all |

**Example:** `POST /admin/run-ingestion?oem=Ashok%20Leyland`

**Response:** Array of ingestion results per OEM.

---

### 14. GET `/admin/review-queue`

**Purpose:** Human review queue for data quality decisions (approve/reject/modify proposed values).

**Response:**
```json
[
  {
    "id": "uuid",
    "productId": "uuid",
    "reviewType": "field_conflict",
    "fieldName": "gvw",
    "proposedValue": "55000",
    "reason": "Conflict between two sources",
    "status": "pending",
    "decisionValue": null,
    "createdAt": "2026-07-19T12:00:00Z"
  }
]
```

---

### 15. POST `/admin/review-queue/{review_id}`

**Purpose:** Make a decision on a review queue item.

**Path Param:** `review_id` — UUID of the review item.

**Request Body:**
```json
{
  "status": "approved",
  "decisionValue": "55000"
}
```

`status` must be one of: `approved`, `rejected`, `modified`

**Response:** Updated review item object.

**Errors:**
| Code | Meaning |
|------|---------|
| 400 | Invalid status value |
| 404 | Review item not found |

---

### 16. GET `/admin/observability`

**Purpose:** Comprehensive system observability metrics (product counts, source counts, evidence quality, etc.).

**Response:** Nested dict with observability data from `ProductRegistryService`.

---

### 17. GET `/admin/retrieval-diagnostics`

**Purpose:** Debug endpoint — runs query classification, source discovery, reading, extraction, validation, and retrieval, returning diagnostics at each stage.

**Query Params:**
| Param | Type | Required |
|-------|------|----------|
| `query` | string | ✅ |

**Response:**
```json
{
  "query": "Tata Prima payload",
  "queryType": "product_specs",
  "requestedOems": ["Tata Motors CV"],
  "structuredResultsFound": 3,
  "exactResultsFound": 1,
  "vectorResultsFound": 8,
  "graphResultsFound": 4,
  "sourceCount": 5,
  "productCount": 3,
  "sources": ["https://..."],
  "products": ["Tata Prima 4928.S", "..."]
}
```

---

### 18. POST `/admin/testing-docx`

**Purpose:** Generate automated test results as a DOCX document.

**Request Body:**
```json
{
  "conversation": [...],
  "reports": [...],
  "metadata": {},
  "timestamps": {}
}
```

**Response:** Binary `.docx` file download (filename: `draf_automated_test_results.docx`)

---

### 19. GET `/research/{research_id}`

**Purpose:** Retrieve a previously saved research session by ID.

**Path Param:** `research_id` — UUID returned in `AgentReport.researchId`

**Response:**
```json
{
  "id": "uuid",
  "query": "Ashok Leyland portfolio",
  "status": "completed",
  "report": { ...AgentReport... }
}
```

**Errors:** 404 if not found.

---

### 20. GET `/sources/{product}`

**Purpose:** Get all known sources for a given product name.

**Path Param:** `product` — product name (fuzzy matched).

**Response:** Array of source objects matching the product.

---

### 21. GET `/graph/health`

**Response:**
```json
{
  "status": "ok",
  "connected": true,
  "database": "neo4j",
  "nodeCount": 284,
  "relationshipCount": 431
}
```

Error response (when Neo4j unavailable):
```json
{"status": "error", "connected": false, "error": "..."}
```

---

### 22. GET `/graph/summary`

**Response:**
```json
{
  "labels": ["OEM", "Product", "Category", "Application", "Feature"],
  "relationshipTypes": ["MAKES", "BELONGS_TO", "USED_FOR", "COMPETES_WITH", "HAS_FEATURE"]
}
```

---

### 23. GET `/graph/search`

**Query Params:**
| Param | Type | Default |
|-------|------|---------|
| `q` | string | required |
| `limit` | int | 20 |

**Response:** Array of matching node objects from Neo4j.

---

### 24. GET `/graph/neighborhood`

**Query Params:**
| Param | Type | Default |
|-------|------|---------|
| `entity` | string | required |
| `depth` | int | 2 |
| `limit` | int | 50 |

**Response:** Array of nodes and relationships within `depth` hops of `entity`.

---

### 25. POST `/graph/sync`

**Purpose:** Sync `data/products.json` to Neo4j and refresh all relationships.

**Response:**
```json
{"status": "synced", "products": 47}
```

---

### 26. GET `/graph/cypher-presets`

**Response:** Array of preset Cypher queries with labels:
```json
[
  {"label": "Node count by label", "query": "MATCH (n) RETURN labels(n)[0] AS label, count(n) ..."},
  {"label": "All OEMs", "query": "MATCH (o:OEM) RETURN o.name ..."},
  {"label": "OEM → Products", "query": "MATCH (o:OEM)-[:MAKES]->(p:Product) ..."},
  ...
]
```

---

### 27. POST `/graph/cypher`

**Purpose:** Execute an arbitrary read Cypher query against Neo4j.

**Request Body:**
```json
{
  "query": "MATCH (o:OEM)-[:MAKES]->(p:Product) WHERE o.name = $oem RETURN p",
  "params": {"oem": "Tata Motors CV"}
}
```

> ⚠️ **Security Note:** Validate and sanitize Cypher queries in production. Use parameterized queries always.

**Response:** Array of row objects. Neo4j Node/Relationship objects are serialized as:
```json
{"_type": "node", "id": "4:...", "labels": ["Product"], "properties": {...}}
```

**Errors:** 500 if Cypher syntax error or execution failure.

---

## Key Schemas

### QueryRequest
```typescript
{
  query: string;          // 2–500 chars
  model_version?: string; // "Portfolio_V1" | "Portfolio_V2"
  max_thinking?: boolean; // default false
}
```

### AgentReport
```typescript
{
  query: string;
  answer: string;
  executiveSummary: string;
  keyFindings: {heading: string; body: string}[];
  specs: {label: string; value: string}[];
  comparisonHeaders: [string, string] | null;
  advantages: {entity: string; points: string[]}[];
  disadvantages: {entity: string; points: string[]}[];
  recommendation: string;
  sources: SourceRef[];
  oemCoverage: OemCoverage[];
  retrievalDiagnostics: RetrievalDiagnostics;
  researchId: string;       // UUID — use for /research/{id}
  researchInsights: string[];
  competitiveBenchmark: CompetitiveBenchmark[];
  procurementAnalysis: ProcurementAssessment[];
  riskAnalysis: RiskAssessment[];
  trustScore: number;       // 0–100
  decisionSummary: DecisionSummary[];
  conflictRecords: ConflictRecord[];
}
```

### SourceRef
```typescript
{
  title: string;
  url: string;
  official: boolean;
  snippet: string | null;
  publishedAt: string | null;
  lastUpdatedAt: string | null;
  accessedAt: string | null;
  type: "web" | "pdf";
  evidenceCount: number;
}
```
