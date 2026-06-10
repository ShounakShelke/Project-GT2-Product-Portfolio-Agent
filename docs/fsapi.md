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
| `GET` | `/health` | Returns API readiness, DRAF branding, hybrid retrieval status, provider readiness booleans, and the 34-OEM scope. |
| `POST` | `/query` | Runs the full research pipeline and returns one `AgentReport`. |
| `POST` | `/query/stream` | Streams NDJSON research events and the final `AgentReport`. |
| `POST` | `/portfolio/docx` | Runs backend portfolio discovery/extraction and returns a downloadable DOCX report. |
| `GET` | `/products` | Returns current fallback/demo product records from seed knowledge. |
| `GET` | `/manufacturers` | Returns all 34 configured OEMs from `backend/app/config/oem_registry.json`. |
| `GET` | `/research/{research_id}` | Returns a stored research session by ID. |
| `GET` | `/sources/{product}` | Returns source references matching a product/source query, falling back to available seed sources. |

## Admin And Diagnostics Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/admin/oem-coverage` | Returns OEM support level, products discovered/extracted, PDF/page counts, facts extracted, last crawl, coverage percent, evidence percent, and next action. |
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
oemCoverage
retrievalDiagnostics
researchId
```

The frontend primarily renders:

- `answer`
- `sources`

Legacy report fields remain for compatibility.

## `POST /portfolio/docx`

Request:

```json
{
  "oem": "Ashok Leyland",
  "columns": ["Image", "Name", "Application", "Price", "Payload", "GVW", "Passengers", "Range"]
}
```

Response:

```text
application/vnd.openxmlformats-officedocument.wordprocessingml.document
```

The generated Word document includes a product portfolio table with these columns:

```text
IMAGE | NAME | APPLICATION | PRICE | PAYLOAD | GVW | PASSENGERS | RANGE
```

The backend enforces these eight business-facing columns even if a caller sends a different column
list. Portfolio/category/company rows are filtered out before the table is written. Price cells show
only a price such as `₹39.03 Lakh` or `Not Publicly Available`; payload cells show only the final
payload value. Image cells are reserved for validated vehicle image media and never show placeholder
debug text. A report-generation date/time appears above the portfolio table in `DD/MM/YY HH:MM`
format. Temporary image files are removed after the DOCX is saved.

## `GET /health`

Provider readiness is exposed without secret values:

```json
{
  "status": "ok",
  "platform": "DRAF",
  "providers": {
    "searchPrimary": "tavily",
    "searchSecondary": "firecrawl",
    "llmPrimary": "gemini",
    "llmFallback": "groq",
    "tavilyConfigured": true,
    "firecrawlConfigured": true,
    "geminiConfigured": true,
    "groqConfigured": true
  }
}
```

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
  "answer": "Markdown answer",
  "sources": [],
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

Source references are returned in the dedicated `sources` payload and rendered in the Sources panel.
The chatbot answer body does not duplicate source URLs, source metadata, or source lists.

## Current Capability Notes

- `/health` never returns provider secret values; it only reports whether each provider is configured.
- The Portfolio Generator uses `/portfolio/docx`, not the chatbot stream.
- The Portfolio Generator can add, edit, and delete DOCX columns before generation.
- Generated portfolio DOCX files show report date/time above the fixed eight-column business table, followed by Upcoming Models and Sources sections.
- Chatbot answers use Tavily/Firecrawl live search and Gemini/Groq synthesis when `ENABLE_LIVE_FETCH=true`; local evidence remains the fallback path.
- Vahan Dashboard is included as a government source for market/registration context.
- Volvo, Scania, and Tata remain verified demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz now have official evidence bootstrap sources and can produce portfolio analysis from product-family evidence.
- Other configured OEMs have official crawl seeds and appear in discovery/coverage dashboards; deeper product extraction depends on ingestion.
- `catalog.py` is fallback/demo knowledge, not the primary long-term retrieval layer.
