# DRAF API Contract

Base URL:

```text
http://127.0.0.1:8000
```

## Runtime Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Backend/provider readiness and 34-OEM scope. |
| `POST` | `/query` | Runs research and returns one report. |
| `POST` | `/query/stream` | Streams NDJSON progress and final report. |
| `POST` | `/portfolio/preview` | Registry-backed grouped portfolio JSON. |
| `POST` | `/portfolio/docx` | Registry-backed DOCX catalogue. |
| `GET` | `/manufacturers` | 34 configured OEMs. |
| `GET` | `/products` | Demo/fallback product records. |

## Admin Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/admin/oem-coverage` | OEM support and extraction coverage. |
| `GET` | `/admin/discovery-status` | Configured/discovered/ingested/extracted counts. |
| `GET` | `/admin/discovery-plan` | Crawl seed plan for OEMs. |
| `GET` | `/admin/ingestion-schedule` | Planned ingestion cadence. |
| `GET` | `/admin/ingestion-jobs` | Persisted ingestion job history. |
| `POST` | `/admin/run-ingestion?oem={name}` | Trigger one-OEM or all-OEM ingestion. |
| `GET` | `/admin/review-queue` | Low-confidence/conflict/inferred review items. |
| `POST` | `/admin/review-queue/{id}` | Approve, reject, or modify a review item. |
| `GET` | `/admin/observability` | Registry metrics and quality counters. |
| `GET` | `/admin/retrieval-diagnostics?query={query}` | Retrieval/debug counts. |

## Portfolio Preview Shape

`POST /portfolio/preview` returns:

```text
oem
generatedAt
categories[].category
categories[].vehicles[]
categories[].vehicles[].fields
categories[].vehicles[].trust
upcomingModels[]
sources[]
diagnostics.confidenceSummary
fleetImplications
procurementImplications
operationalImplications
businessImpact
```

`diagnostics.confidenceSummary` contains total products, field completion percent, payload coverage percent, image coverage percent, Tier 1 evidence count, missing payload count, and missing GVW count.

## Portfolio DOCX Contract

DOCX tables use only:

```text
IMAGE | NAME | APPLICATION | PRICE | PAYLOAD | GVW | PASSENGERS | RANGE
```

Cells use `Not Publicly Available` for unavailable values. The Sources section should show Tier 1 and Tier 2 sources only.

## Health Providers

`/health` reports provider readiness booleans for Tavily, Firecrawl, Gemini, Groq, Google CSE, and Gemini Vision validation. It never returns keys.
