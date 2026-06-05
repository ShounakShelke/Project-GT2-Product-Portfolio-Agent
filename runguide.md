# Run Guide

## One-Click Windows Launcher

From the project root, double-click:

```text
run-mac26i.bat
```

It starts:

- Backend API at `http://127.0.0.1:8000`
- Frontend at `http://127.0.0.1:5173`

Keep both terminal windows open while using the app.

## Backend Local

```powershell
cd backend
python -m pip install -e ".[test]"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

SQLite fallback is the default:

```text
sqlite+aiosqlite:///./mac_local.db
```

Local DB file:

```text
backend/mac_local.db
```

## Frontend Local

```powershell
cd frontend
npm install
$env:VITE_MAC_API_URL="http://127.0.0.1:8000"
npm run dev -- --host 127.0.0.1 --port 5173
```

Open:

```text
http://127.0.0.1:5173
```

## Docker

```powershell
docker compose up --build
```

Services:

- Backend: `http://127.0.0.1:8000`
- PostgreSQL: `localhost:5432`
- Qdrant: `http://127.0.0.1:6333`

The local demo can run without PostgreSQL or Qdrant because SQLite and deterministic local retrieval are available.

## High-Accuracy RAG Pipeline

Optional dependencies:

```powershell
cd backend
python -m pip install -e ".[rag]"
```

Initialize DB:

```powershell
python scripts\high_accuracy_rag_pipeline.py init
```

Scrape official PDFs:

```powershell
python scripts\high_accuracy_rag_pipeline.py scrape --model "Volvo FM Electric" --use-bing
```

Parse PDFs:

```powershell
python scripts\high_accuracy_rag_pipeline.py parse
```

Extract JSON specs:

```powershell
python scripts\high_accuracy_rag_pipeline.py extract
```

Build hybrid index:

```powershell
python scripts\high_accuracy_rag_pipeline.py index
```

Query:

```powershell
python scripts\high_accuracy_rag_pipeline.py query "What is the GCW and battery setup of Volvo FM Electric?"
```

Optional environment variables:

| Variable | Purpose |
|---|---|
| `BING_SEARCH_API_KEY` | Enables PDF search with `filetype:pdf site:...`. |
| `OPENAI_API_KEY` | Enables strict LLM JSON extraction. |
| `OPENAI_EXTRACTION_MODEL` | Defaults to `gpt-4o-mini`. |

## Tests

Backend:

```powershell
cd backend
python -m pytest
```

Current result:

```text
12 passed
```

Frontend build:

```powershell
cd frontend
npm run build
```

In the Codex sandbox, Vite/esbuild may require approved spawn permission. Outside the sandbox, the normal command should work.

## Manual Behavior Checks

After starting the app, verify these behaviors:

- A simple query can return a short answer of up to 4-5 sentences.
- A broad query can return a long answer without an artificial length cap.
- Comparisons can render as tables.
- Product/spec questions can render as bullets or tables.
- Missing values show `That information was not found in the verified sources reviewed.`
- The same answer block should not be duplicated.
- Out-of-scope questions should not fall back to a random OEM answer.
- Sources and trustability should remain visible below the answer.

## Troubleshooting

- If Python cannot import `fitz`, install backend dependencies or `pymupdf`.
- If `unstructured` is unavailable, the high-accuracy parser falls back to PyMuPDF layout parsing.
- If no `OPENAI_API_KEY` is set, JSON extraction falls back to rules-based extraction.
- If no `BING_SEARCH_API_KEY` is set, PDF discovery uses seed pages and manual `--pdf-url` inputs.
- If a query is unrelated to supported commercial vehicles, the app returns `That information was not found in the verified sources reviewed.`
