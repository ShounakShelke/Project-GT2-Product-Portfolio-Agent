# Project MAC26i

Project MAC26i is a commercial-vehicle product intelligence workstation for Volvo Trucks, Scania, and Tata Motors Commercial Vehicles. It combines a React chat UI with a FastAPI backend, source-backed product facts, trust scoring, and a new high-accuracy RAG pipeline for official PDF ingestion and hybrid retrieval.

## Current Status

The project is now backend-connected and no longer a frontend-only simulation.

- Frontend streams live backend logs through `POST /query/stream`.
- Pipeline status advances step by step with deliberate pacing for readable animation.
- The PitBox keeps running across multiple queries.
- The final answer format is strict:
  - `1. Answer`
  - `2. Sources`
  - `3. Trustability`
- Answer generation avoids RAG meta-commentary.
- Missing fields use: `That information was not found in the verified sources reviewed.`
- Comparisons render as Markdown tables.
- Out-of-scope queries such as passenger cars do not fall back to commercial-vehicle answers.
- `run-mac26i.bat` starts backend and frontend in one click on Windows.

## Supported Scope

- Volvo Trucks
- Scania
- Tata Motors Commercial Vehicles

The current built-in catalog lives in:

```text
backend/app/services/catalog.py
```

The high-accuracy PDF/RAG pipeline lives in:

```text
backend/scripts/high_accuracy_rag_pipeline.py
backend/rag_pipeline.config.example.json
```

## Databases

### App Database

Default app DB:

```text
backend/mac_local.db
```

Type:

```text
SQLite via SQLAlchemy async
```

Stores:

- manufacturers
- products
- source pages
- product attributes
- extracted facts
- comparisons
- query history
- research sessions
- trust assessments

### High-Accuracy RAG Database

Generated DB:

```text
backend/app/storage/high_accuracy_rag/oem_truck_specs.db
```

Stores:

- downloaded official PDF metadata
- parsed PDF text/table blocks
- strict `VehicleSpec` JSON records
- retrieval units for BM25/vector search
- local embeddings

Generated RAG storage is ignored by git.

## Dynamic Answer Rules

The outer report structure stays consistent:

```text
1. Answer
2. Sources
3. Trustability
```

Inside `1. Answer`, the agent should behave dynamically, closer to ChatGPT:

- A simple factual query can be answered in a short response of up to 4-5 sentences.
- A product profile, comparison, procurement recommendation, market analysis, or strategy query can be as long as needed.
- Tables, bullets, paragraphs, ranked lists, and mixed formats are all acceptable when useful.
- Comparisons should usually use tables because tables reduce ambiguity.
- The agent should not have an artificial maximum answer length.
- The agent should not repeat the same block twice.
- The answer must remain grounded in retrieved/source-backed context.
- Missing values use: `That information was not found in the verified sources reviewed.`
- Sources and trustability remain separate sections.

## Main Architecture

```text
User Query
  -> React Workstation
  -> POST /query/stream
  -> Query Router
  -> Planner
  -> Source Discovery
  -> Reader
  -> Extraction
  -> Validation
  -> Trust Engine
  -> Report Agent
  -> Frontend Answer / Sources / Trustability
```

## High-Accuracy RAG Architecture

```text
Stage 1: Deep official PDF scraping
Stage 2: Vision/table-preserving PDF parsing
Stage 3: Strict JSON pre-extraction into SQLite
Stage 4: Hybrid BM25 + dense retrieval with RRF
```

The new pipeline is designed to reduce false negatives caused by broken PDF table chunking and vector-only retrieval.

## Run One Click

Double-click:

```text
run-mac26i.bat
```

It starts:

```text
Backend:  http://127.0.0.1:8000
Frontend: http://127.0.0.1:5173
```

Keep both terminal windows open while using the app.

## Run Locally

Backend:

```powershell
cd backend
python -m pip install -e ".[test]"
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd frontend
npm install
$env:VITE_MAC_API_URL="http://127.0.0.1:8000"
npm run dev -- --host 127.0.0.1 --port 5173
```

## High-Accuracy RAG Commands

Initialize:

```powershell
cd backend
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

Extract strict JSON:

```powershell
python scripts\high_accuracy_rag_pipeline.py extract
```

Build hybrid retrieval index:

```powershell
python scripts\high_accuracy_rag_pipeline.py index
```

Query local RAG:

```powershell
python scripts\high_accuracy_rag_pipeline.py query "What is the GCW and battery setup of Volvo FM Electric?"
```

Optional dependencies:

```powershell
cd backend
python -m pip install -e ".[rag]"
```

Optional environment variables:

| Variable | Purpose |
|---|---|
| `BING_SEARCH_API_KEY` | Enables `filetype:pdf site:...` discovery. |
| `OPENAI_API_KEY` | Enables LLM JSON extraction. |
| `OPENAI_EXTRACTION_MODEL` | Defaults to `gpt-4o-mini`. |

## API Endpoints

```text
GET  /health
POST /query
POST /query/stream
GET  /products
GET  /manufacturers
GET  /research/{research_id}
GET  /sources/{product}
```

The frontend uses:

```text
POST /query/stream
```

## Verification

Current backend verification:

```text
12 tests passed
```

Frontend production build was verified with Vite/esbuild permission.

## Documentation

- `architecture.md`: system and high-accuracy RAG architecture.
- `wrkf.md`: file map and workflow.
- `fsapi.md`: API contract.
- `research.md`: scraping, parsing, extraction, and retrieval strategy.
- `demo.md`: demo questions and expected behavior.
- `runguide.md`: setup and troubleshooting.
- `informatics.md`: design rationale and tradeoffs.
