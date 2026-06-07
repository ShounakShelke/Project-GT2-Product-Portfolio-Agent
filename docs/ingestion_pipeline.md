# Ingestion Pipeline

DRAF ingestion supports HTML, PDF, brochures, specification sheets, product catalogs, and press releases.

Current implementation:

- `backend/app/ingestion/framework.py` normalizes reader output into ingestion records.
- `backend/scripts/draf_ingestion_pipeline.py` performs PDF-first local ingestion and retrieval.
- Raw documents are stored with source URL, source type, title, manufacturer, and local path metadata.

Durable layers:

- raw content
- parsed content blocks
- structured facts
- retrieval units
- source provenance
- version/change records
