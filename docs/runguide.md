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

## Provider Environment

The backend reads provider settings from the project-root `.env` and from `backend/.env` if present. Keep these files ignored by git.

```text
TAVILY_API_KEY
FIRECRAWL_API_KEY
GEMINI_API_KEY
GROQ_API_KEY
GEMINI_MODEL=gemini-2.0-flash
GROQ_MODEL=llama-3.3-70b-versatile
SEARCH_PRIMARY_PROVIDER=tavily
SEARCH_SECONDARY_PROVIDER=firecrawl
LLM_PRIMARY_PROVIDER=gemini
LLM_FALLBACK_PROVIDER=groq
ENABLE_LIVE_FETCH=true
```

Use `GET /health` to confirm whether each provider is configured. The endpoint reports boolean readiness only. When `ENABLE_LIVE_FETCH=true`, chatbot answers attempt Tavily and Firecrawl search, then Gemini generation with Groq fallback.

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

## Portfolio DOCX

```powershell
curl -X POST "http://127.0.0.1:8000/portfolio/docx" `
  -H "Content-Type: application/json" `
  -d "{\"oem\":\"Ashok Leyland\",\"columns\":[\"Image\",\"Name\",\"Application\",\"Price\",\"Payload\",\"GVW\",\"Passengers\",\"Range\"]}" `
  --output ashok_leyland_portfolio.docx
```

Portfolio DOCX generation runs independently from chatbot. The generated table embeds product image
media only when a validated vehicle image is discovered, filters out category/portfolio/company rows,
uses only the fixed eight business-facing columns, shows report date/time above the portfolio, keeps
price/payload cells clean, adds Upcoming Models and Sources sections after the table, and deletes
temporary image files after the document is saved.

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

Latest checked status on 2026-06-10:

- Frontend build passed after allowing Vite/esbuild to spawn its worker.
- Backend `pytest tests -q` passed with 32 tests.
- Portfolio DOCX smoke check generated a Tata Motors Commercial Vehicles report with 4 actual vehicle
  rows, fixed eight-column output, no category/portfolio row, no empty product-table cells, source
  dates present, and no temporary PNG files left behind when live image fetch was disabled.
