# DRAF Run Guide

## One-Click Run

```text
run-draf.bat
```

Default URLs:

```text
Backend:  http://127.0.0.1:8000
Frontend: http://127.0.0.1:5173
```

## Manual Backend

```powershell
cd backend
python -m pip install -e ".[test]"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If port `8000` is already in use, stop the existing process or run on another port and update `VITE_DRAF_API_URL`.

## Manual Frontend

```powershell
cd frontend
npm install
$env:VITE_DRAF_API_URL="http://127.0.0.1:8000"
npm run dev -- --host 127.0.0.1 --port 5173
```

## Local Database

```text
backend/draf_local.db
```

## Admin Checks

```powershell
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/admin/oem-coverage
curl http://127.0.0.1:8000/admin/discovery-status
```

## Ingestion Runner

```powershell
curl -X POST "http://127.0.0.1:8000/admin/run-ingestion?oem=Ashok%20Leyland"
```

## Retrieval Diagnostics

```powershell
curl "http://127.0.0.1:8000/admin/retrieval-diagnostics?query=Analyze%20Ashok%20Leyland%20commercial%20vehicle%20portfolio."
```

## CLI Ingestion Utility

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

## Verification

```powershell
cd backend
pytest tests -q

cd ..\frontend
npm run build
```

On Windows, Vite/esbuild may require permission to spawn its build worker in restricted environments.
