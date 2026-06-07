# DRAF Informatics

DRAF avoids a common RAG failure: treating missing retrieval as missing truth.

## Why Hybrid Storage Exists

- Raw JSON/files preserve source provenance.
- Ingestion records preserve source type, OEM, title, hash, and metadata.
- SQLite stores structured entities, facts, source pages, trust assessments, and research sessions.
- Vector units support semantic questions.
- Knowledge graph relationships support portfolio and reasoning context.

## Why Catalog Remains

`backend/app/services/catalog.py` is fallback demo data for stable Volvo/Scania/Tata demos. It is not the primary long-term product intelligence source.

## Why Coverage Diagnostics Matter

An OEM can be:

```text
Configured
Discovered
Ingested
Extracted
Retrievable
Research Ready
```

DRAF now exposes these states through:

```text
GET /admin/oem-coverage
GET /admin/discovery-status
```

## Why Retrieval Diagnostics Matter

When an answer is weak, `GET /admin/retrieval-diagnostics?query=...` shows whether the failure came from:

- no structured facts
- no exact model match
- no graph context
- no vector hits
- no sources
- no extracted products

This makes failures fixable instead of mysterious.

## Current Practical Upgrade

Ashok Leyland and Daimler India/BharatBenz moved from "configured only" to official evidence bootstrap support. They can now produce portfolio/family answers while deeper source ingestion continues to grow.
