# Research Strategy

DRAF researches commercial vehicle products by separating evidence gathering from answer generation.

## Current Evidence Sources

- Verified seed knowledge for Volvo, Scania, and Tata.
- Optional live HTML fetch when enabled.
- PDF-first ingestion through `backend/scripts/draf_ingestion_pipeline.py`.
- Config-driven OEM registry for the full 34-company ecosystem.

## Missing Evidence Rule

If an OEM is configured but no product evidence has been ingested, DRAF says that verified evidence has not been ingested yet. It does not invent products or specifications.

## Research Output

Every substantial answer should include:

- Answer
- Research Insights
- Sources
- Trustability

The answer should explain what the facts mean for operations, fleet planning, procurement risk, and business decisions.
