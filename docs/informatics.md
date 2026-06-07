# DRAF Informatics

DRAF avoids a common RAG failure: treating missing retrieval as missing truth.

## Why Hybrid Storage Exists

- Raw JSON/files preserve source provenance.
- SQLite stores structured facts and research sessions.
- Vector units support semantic questions.
- Knowledge graph relationships support future reasoning.

## Why Seed Knowledge Remains

The verified Volvo, Scania, and Tata data keeps the MVP usable while ingestion grows. Seed knowledge is a bootstrap layer, not the long-term product intelligence source.

## Why Configured OEMs Are Different From Out-of-Scope Queries

An OEM in the registry is in scope even if no evidence has been ingested yet. DRAF should tell the user ingestion is needed, not return unrelated products.
