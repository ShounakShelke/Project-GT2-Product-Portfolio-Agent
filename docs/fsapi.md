# DRAF API Contract

Base URL:

```text
http://127.0.0.1:8000
```

Frontend environment variable:

```text
VITE_DRAF_API_URL
```

## `GET /health`

Returns backend readiness, DRAF platform name, hybrid retrieval status, and configured OEM scope.

## `GET /manufacturers`

Returns all 34 configured OEMs from `backend/app/config/oem_registry.json`.

## `POST /query/stream`

Streams NDJSON events:

- `log`
- `step`
- `report`
- `error`

## Report Shape

The frontend primarily renders:

- `answer`
- `sources`
- `trust`

Legacy fields such as `executiveSummary`, `keyFindings`, and `specs` remain in the API for compatibility, but the DRAF UI displays the research answer flow rather than dashboard report cards.
