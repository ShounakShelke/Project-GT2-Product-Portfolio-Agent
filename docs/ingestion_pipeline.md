# Ingestion Pipeline

DRAF ingestion supports HTML, PDFs, brochures, specification sheets, product catalogs, press releases, and official portfolio pages.

## Current Components

| Component | Path | Role |
|---|---|---|
| Ingestion Framework | `backend/app/ingestion/framework.py` | Normalizes source documents into ingestion records, parsed blocks, retrieval units, and change records. |
| Pipeline Runner | `backend/app/ingestion/pipeline_runner.py` | Runs discovery, reading, extraction, validation, embedding, and graph update for one OEM or all OEMs. |
| Scheduler | `backend/app/ingestion/scheduler.py` | Creates daily ingestion jobs for every configured OEM. |
| CLI Pipeline | `backend/scripts/draf_ingestion_pipeline.py` | Local PDF-first utility for scripted ingestion stages. |
| Storage Service | `backend/app/services/storage_service.py` | Stores raw documents, ingestion records, extracted products, and reports. |

## Admin Runner

Run one OEM:

```text
POST /admin/run-ingestion?oem=Ashok Leyland
```

Run all configured OEMs:

```text
POST /admin/run-ingestion
```

Runner stages:

```text
Discover official sources
Read webpages/PDF seed documents
Normalize ingestion records
Extract products/product families
Validate facts
Generate vector embeddings
Update graph entity counts
Return run diagnostics
```

## CLI Utility

```powershell
cd backend
python scripts\draf_ingestion_pipeline.py init
python scripts\draf_ingestion_pipeline.py discover
python scripts\draf_ingestion_pipeline.py ingest --models "Volvo FM Electric"
python scripts\draf_ingestion_pipeline.py parse
python scripts\draf_ingestion_pipeline.py extract
python scripts\draf_ingestion_pipeline.py index
python scripts\draf_ingestion_pipeline.py query "What is the GCW and battery setup of Volvo FM Electric?"
```

## Current OEM Evidence Status

- Volvo, Scania, and Tata are verified demo seed knowledge.
- Ashok Leyland and Daimler India/BharatBenz use official evidence bootstrap sources for portfolio extraction.
- The remaining configured OEMs have crawl seeds and discovery plans; deeper product extraction depends on ingestion.

## Change Detection

`IngestionFramework.detect_change(...)` classifies sources as:

- `new_source`
- `unchanged`
- `modified_source`

These records are represented by the `change_records` database model.

## Success Target

A newly discovered official product page or PDF should become:

```text
Source document
  -> ingestion record
  -> parsed block
  -> extracted product/fact
  -> retrieval unit
  -> graph relationship
  -> answerable evidence
```
