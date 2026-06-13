# DRAF Run Guide

## Start

```text
run-draf.bat
```

Manual backend:

```powershell
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Manual frontend:

```powershell
cd frontend
$env:VITE_DRAF_API_URL="http://127.0.0.1:8000"
npm run dev -- --host 127.0.0.1 --port 5173
```

## Environment

```text
TAVILY_API_KEY
FIRECRAWL_API_KEY
GEMINI_API_KEY
GROQ_API_KEY
GOOGLE_CSE_API_KEY
GOOGLE_CSE_ID
ENABLE_LIVE_FETCH=true
ENABLE_GEMINI_VISION_VALIDATION=false
```

## Fast Verification

Use this when full tests are too slow:

```powershell
python -m compileall backend\app -q
python -m pytest backend\tests\test_portfolio_intelligence.py -q
```

If the focused pytest exceeds four minutes, stop it and record the result as skipped due to long-running API/database setup.

## Full Verification

```powershell
cd backend
python -m pytest

cd ..\frontend
npm run build
```

## Useful Admin Checks

```powershell
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/admin/observability
curl http://127.0.0.1:8000/admin/review-queue
curl http://127.0.0.1:8000/admin/ingestion-jobs
curl -X POST "http://127.0.0.1:8000/admin/run-ingestion?oem=Ashok%20Leyland"
```

## Portfolio

```powershell
curl -X POST "http://127.0.0.1:8000/portfolio/preview" `
  -H "Content-Type: application/json" `
  -d "{\"oem\":\"Tata Motors CV\"}"
```

```powershell
curl -X POST "http://127.0.0.1:8000/portfolio/docx" `
  -H "Content-Type: application/json" `
  -d "{\"oem\":\"Tata Motors CV\"}" `
  --output tata_portfolio.docx
```

Portfolio outputs should be registry-backed, grouped by category, use concise unavailable text, and display Tier 1/Tier 2 sources only.
