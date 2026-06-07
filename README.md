# DRAF

DRAF means **Deep Research Agent Flow**. It is a commercial-vehicle product intelligence platform that discovers, stores, relates, retrieves, explains, compares, and recommends OEM products from verified evidence.

The current implementation is a working MVP plus scalable platform scaffolding. Volvo, Scania, and Tata remain available as verified seed knowledge for demos, while the wider OEM ecosystem is now configuration-driven through `backend/app/config/oem_registry.json`.

## Current Status

- Frontend streams live backend research logs through `POST /query/stream`.
- The UI is branded as DRAF and renders a chat-style research answer.
- Final response flow is Answer, Research Insights, Sources, Trustability.
- `/health` and `/manufacturers` read the 34-OEM registry instead of a hardcoded three-OEM scope.
- Configured OEMs without ingested evidence return a clear “not ingested yet” answer instead of fake product claims.
- The backend now runs ingestion normalization, knowledge graph assembly, hybrid retrieval, answer generation, and trust scoring during the query flow.
- `run-draf.bat` starts backend and frontend in one click on Windows.

## One-Click Run

```text
run-draf.bat
```

Default URLs:

```text
Backend:  http://127.0.0.1:8000
Frontend: http://127.0.0.1:5173
```

## Core Runtime Flow

```text
User Query
  -> Query Router
  -> Research Planner
  -> Discovery Agent
  -> Reader / PDF Agent
  -> Ingestion Framework
  -> Extraction Agent
  -> Validation Agent
  -> Knowledge Graph
  -> Hybrid Retrieval
  -> Research Synthesis / Report Agent
  -> Trust Engine
  -> Frontend
```

## Storage

Default app database:

```text
backend/draf_local.db
```

DRAF uses layered storage:

- JSON/raw files for traceable extraction artifacts
- SQLite for structured truth and research history
- local vector units for semantic retrieval
- graph entities and relationships for future reasoning

Generated runtime storage and databases are ignored by git.

## OEM Registry

The 34 required OEMs are configured in:

```text
backend/app/config/oem_registry.json
```

New OEM onboarding should update this config first. No product facts should be hardcoded for new OEMs unless they are verified seed data.

Configured companies:

```text
ALTIGREEN
ARRIVAL
ASHOK LEYLAND LIMITED
ASHWA MOBILITY
ATUL AUTO
BLUE ENERGY MOTORS
DAF TRUCKS
DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD
EINRIDE
EKA MOBILITY
EULER MOTORS PVT LTD
FORCE MOTORS LIMITED
GREENPOWER MOTOR
ISUZU INDIA
JBM AUTO LIMITED
KINETIC GREEN
LION ELECTRIC
MONTRA ELECTRIC
NIKOLA
OLECTRA GREENTECH LIMITED
OMEGA SEIKI MOBILITY
PIAGGIO VEHICLES INDIA
PROTERRA
SCANIA INDIA
SML ISUZU LIMITED
STROM MOTORS
SWITCH MOBILITY LIMITED
TATA MOTORS LIMITED CV
VAYVE MOBILITY
VE COMMERCIAL VEHICLES LIMITED
VOLTA TRUCKS
VOLVO BUSES INDIA
WARDWIZARD INNOVATIONS
XOS TRUCKS
```

## Ingestion Pipeline

The local PDF-first ingestion utility is:

```text
backend/scripts/draf_ingestion_pipeline.py
```

Commands:

```powershell
cd backend
python scripts\draf_ingestion_pipeline.py init
python scripts\draf_ingestion_pipeline.py ingest --models "Volvo FM Electric"
python scripts\draf_ingestion_pipeline.py discover
python scripts\draf_ingestion_pipeline.py parse
python scripts\draf_ingestion_pipeline.py extract
python scripts\draf_ingestion_pipeline.py index
python scripts\draf_ingestion_pipeline.py query "What is the GCW and battery setup of Volvo FM Electric?"
```

## Answer Policy

DRAF answers as a product intelligence analyst, not a static spec sheet.

- Important facts should include interpretation and operational/business impact.
- Missing data is not guessed.
- Sources and trustability stay separate from the answer body.
- Configured OEMs with no ingested evidence are marked as not yet ingested.
- Trustability explains evidence count, official source count, missing information, conflicts, and verification status.

## Key Docs

- `docs/architecture.md`
- `docs/agent_architecture.md`
- `docs/ingestion_pipeline.md`
- `docs/retrieval_architecture.md`
- `docs/knowledge_graph.md`
- `docs/trust_engine.md`
- `docs/evaluation.md`
- `docs/demo.md`
- `docs/runguide.md`
