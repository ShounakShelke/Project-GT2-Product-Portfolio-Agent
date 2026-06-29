# Architecture

The system uses a highly decoupled stack:

- **Frontend**: React (TanStack Start), TailwindCSS, Force Graph 2D.
- **Backend**: FastAPI (Python), httpx.
- **Local DB**: SQLite (`draf_local.db`).
- **Knowledge Graph**: Neo4j (`neo4j://127.0.0.1:7687`).
- **Inference**: Configurable LLM via `/chat/completions`.

Data flows from unstructured source files -> SQLite extraction -> Neo4j relationships -> RAG -> Chat UI.
