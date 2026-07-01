# Architecture

The system uses a highly decoupled stack:

- **Frontend**: React (TanStack Start), TailwindCSS, Force Graph 2D.
- **Backend**: FastAPI (Python), httpx.
- **Knowledge Graph (Primary)**: Neo4j (`neo4j://127.0.0.1:7687`).
- **Local DB (Cache/Raw Store)**: SQLite (`draf_local.db`).
- **Vector Search**: FAISS.
- **Inference**: Configurable LLM via `/chat/completions`.

Data flows from:
User -> Query Router -> Neo4j Search -> Vector Search (FAISS) -> SQLite Knowledge Cache -> Internet Search -> Crawler -> Extraction -> Validation -> Neo4j KG Update -> Embedding Update -> Final Response.
