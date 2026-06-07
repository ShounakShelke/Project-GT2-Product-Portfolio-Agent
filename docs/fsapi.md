# DRAF API Contract

Base URL:

```text
http://127.0.0.1:8000
```

Frontend environment variable:

```text
VITE_DRAF_API_URL
```

## Public Runtime Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Returns API readiness, DRAF branding, hybrid retrieval status, and the 34-OEM scope. |
| `POST` | `/query` | Runs the full research pipeline and returns one `AgentReport`. |
| `POST` | `/query/stream` | Streams NDJSON research events and the final `AgentReport`. |
| `GET` | `/products` | Returns current fallback/demo product records from seed knowledge. |
| `GET` | `/manufacturers` | Returns all 34 configured OEMs from `backend/app/config/oem_registry.json`. |
| `GET` | `/research/{research_id}` | Returns a stored research session by ID. |
| `GET` | `/sources/{product}` | Returns source references matching a product/source query, falling back to available seed sources. |

## Admin And Diagnostics Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/admin/oem-coverage` | Returns OEM support level, products discovered/extracted, PDF/page counts, facts extracted, last crawl, coverage percent, trust percent, and next action. |
| `GET` | `/admin/discovery-status` | Returns counts for configured, discovered, ingested, extracted, and research-ready OEMs. |
| `GET` | `/admin/discovery-plan` | Returns seed URLs, PDF search queries, domain boundary settings, and crawl depth for each OEM. |
| `GET` | `/admin/ingestion-schedule` | Returns daily ingestion jobs for every configured OEM. |
| `POST` | `/admin/run-ingestion?oem={name}` | Runs the ingestion pipeline for one OEM or all OEMs when `oem` is omitted. |
| `GET` | `/admin/retrieval-diagnostics?query={query}` | Runs diagnostics for a query and returns structured, exact, vector, graph, source, and product counts. |

## `POST /query`

Request:

```json
{
  "query": "Analyze Ashok Leyland commercial vehicle portfolio."
}
```

Response includes:

```text
query
answer
executiveSummary
keyFindings
specs
advantages
disadvantages
recommendation
sources
trust
oemCoverage
retrievalDiagnostics
researchId
```

The frontend primarily renders:

- `answer`
- `sources`
- `trust`

Legacy report fields remain for compatibility.

## `POST /query/stream`

Streams newline-delimited JSON events:

| Event | Meaning |
|---|---|
| `log` | Terminal/PitBox research progress message. |
| `step` | Active workflow step index. |
| `report` | Final `AgentReport`. |
| `error` | Pipeline error payload. |

## Report Shape

Important response fields:

```json
{
  "answer": "Markdown answer with Research Insights",
  "sources": [],
  "trust": {
    "score": 95,
    "evidenceCount": 18,
    "officialSources": 3,
    "crossVerification": "Passed",
    "status": "TRUSTED"
  },
  "oemCoverage": [
    {
      "oem": "ASHOK LEYLAND LIMITED",
      "evidenceStatus": "Verified evidence available",
      "productsEvaluated": ["Ashok Leyland Trucks"]
    }
  ],
  "retrievalDiagnostics": {
    "structuredResultsFound": 0,
    "exactResultsFound": 0,
    "vectorResultsFound": 3,
    "graphResultsFound": 20,
    "sourceCount": 3,
    "productCount": 6
  }
}
```

## Current Capability Notes

- Volvo, Scania, and Tata remain verified demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz now have official evidence bootstrap sources and can produce portfolio analysis from product-family evidence.
- Other configured OEMs have official crawl seeds and appear in discovery/coverage dashboards; deeper product extraction depends on ingestion.
- `catalog.py` is fallback/demo knowledge, not the primary long-term retrieval layer.
