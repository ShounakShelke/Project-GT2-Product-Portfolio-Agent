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
GOOGLE_CSE_API_KEY
GOOGLE_CSE_ID
GEMINI_MODEL=gemini-2.0-flash
GROQ_MODEL=llama-3.3-70b-versatile
SEARCH_PRIMARY_PROVIDER=tavily
SEARCH_SECONDARY_PROVIDER=firecrawl
LLM_PRIMARY_PROVIDER=gemini
LLM_FALLBACK_PROVIDER=groq
ENABLE_LIVE_FETCH=true
ENABLE_GEMINI_VISION_VALIDATION=false
```

Use `GET /health` to confirm whether each provider is configured. The endpoint reports boolean readiness only. When `ENABLE_LIVE_FETCH=true`, chatbot answers attempt Tavily and Firecrawl search, then Gemini generation with Groq fallback. Portfolio image search can use Google CSE, and Gemini Vision validation can be enabled for image matching. Upcoming Models can use Groq to verify and clean future product candidates.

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

Preview grouped portfolio data before downloading DOCX:

```powershell
curl -X POST "http://127.0.0.1:8000/portfolio/preview" `
  -H "Content-Type: application/json" `
  -d "{\"oem\":\"Ashok Leyland\",\"columns\":[\"Image\",\"Name\",\"Application\",\"Price\",\"Payload\",\"GVW\",\"Passengers\",\"Range\"]}"
```

```powershell
curl -X POST "http://127.0.0.1:8000/portfolio/docx" `
  -H "Content-Type: application/json" `
  -d "{\"oem\":\"Ashok Leyland\",\"columns\":[\"Image\",\"Name\",\"Application\",\"Price\",\"Payload\",\"GVW\",\"Passengers\",\"Range\"]}" `
  --output ashok_leyland_portfolio.docx
```

Portfolio generation runs independently from chatbot. `/portfolio/preview` returns grouped category
JSON for the right-panel preview, and `/portfolio/docx` returns the Word catalogue. DOCX output embeds
product image media only when a validated vehicle image is discovered, filters out category/portfolio/
company rows, uses only the fixed eight business-facing columns, renders separate category tables,
keeps price/payload cells clean, adds Upcoming Models and Sources after the tables, and deletes
temporary image files after the document is saved. Upcoming Models should contain only future
vehicle/product candidates; generic news, old launches, workshops, marketplace text, and generic ARAI
content are rejected, with Groq validation used when configured.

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

Latest checked status:

- Frontend build passed after allowing Vite/esbuild to spawn its worker.
- Backend `python -m pytest` passed with 42 tests and 1 skipped test.
- Portfolio DOCX and preview tests cover grouped category tables, no placeholder images, fixed eight-column output, strict future-product filtering, and Groq-cleaned upcoming model candidates.
