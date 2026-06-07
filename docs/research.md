# Research Strategy

DRAF separates evidence gathering from answer generation. The agent should answer like a commercial vehicle analyst, while the backend stays strict about evidence and traceability.

## Current Evidence Sources

- Verified fallback seed knowledge for Volvo, Scania, and Tata.
- Official evidence bootstrap sources for Ashok Leyland and Daimler India/BharatBenz.
- Config-driven crawl seeds for all 34 OEMs.
- Query-time reader output from discovered sources.
- PDF-first ingestion through `backend/scripts/draf_ingestion_pipeline.py`.
- Admin ingestion runner through `POST /admin/run-ingestion`.

## Research Rules

- Do not invent product names, specifications, or sources.
- When requested OEM coverage is incomplete, show coverage rows and cap trust.
- When official evidence exists, extract product families and explain their operational meaning.
- Keep answer, sources, and trustability visually separate.
- Include `retrievalDiagnostics` so failures can be debugged.

## Current Example

Query:

```text
Analyze Ashok Leyland commercial vehicle portfolio.
```

Current expected behavior:

- products/product families discovered
- use cases explained
- strategic positioning generated
- official sources shown
- trust score produced
- diagnostics returned

## Research Output

Every substantial answer should include:

- Answer
- Research Insights
- Sources
- Trustability

The answer should explain operational impact, fleet implications, procurement risk, and business implications.
