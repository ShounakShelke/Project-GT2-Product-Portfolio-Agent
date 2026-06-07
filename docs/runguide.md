# DRAF Run Guide

## One-Click Run

```text
run-draf.bat
```

## Manual Backend

```powershell
cd backend
python -m pip install -e ".[test]"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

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

## Ingestion Pipeline

```powershell
cd backend
python scripts\draf_ingestion_pipeline.py init
python scripts\draf_ingestion_pipeline.py ingest --models "Volvo FM Electric"
python scripts\draf_ingestion_pipeline.py query "What is the GCW and battery setup of Volvo FM Electric?"
```

## Verification

```powershell
python -m pytest tests
cd ..\frontend
npm run build
```
