# API Keys & Backend Configuration

This frontend runs on a **local mock database**. No live API keys are required to
run the UI. When you are ready to reconnect the FastAPI backend, populate the
following variables and wire them into `src/lib/mock-data.ts` (or a new
`src/lib/api.ts` client).

## Suggested environment variables

```bash
# FastAPI backend
VITE_BACKEND_URL="https://your-fastapi-host"

# Postgres (server-side only — never expose in the frontend)
DATABASE_URL="postgres://user:pass@host:5432/gt2"

# Neo4j (server-side only)
NEO4J_URI="bolt+s://your-neo4j-host:7687"
NEO4J_USER="neo4j"
NEO4J_PASSWORD="__set_in_backend__"

# Vector store / RAG
FAISS_INDEX_PATH="/data/faiss/index.bin"

# LLM provider (server-side only)
OPENAI_API_KEY="__set_in_backend__"
# or
ANTHROPIC_API_KEY="__set_in_backend__"

# Celery broker (Redis is intentionally NOT used in this build)
CELERY_BROKER_URL="amqp://guest:guest@rabbitmq:5672//"
CELERY_RESULT_BACKEND="db+postgresql://user:pass@host:5432/gt2"
```

## Where to wire them in the frontend

Only `VITE_BACKEND_URL` is safe on the client. Everything else must live in
the FastAPI backend and be reached through authenticated endpoints:

- `src/components/chat/ChatWindow.tsx` — replace `generateMockReply()` with a
  `fetch(\`${import.meta.env.VITE_BACKEND_URL}/chat\`, …)` call.
- `src/routes/portfolio.tsx` — replace the simulated pipeline with SSE / polling
  against `/portfolio/generate`.
- `src/routes/knowledge-graph.tsx` — swap `buildGraph()` for a call to
  `/kg/query`.
- `src/routes/test-center.tsx` — call `/system/test` and stream real results.

## Notes

- **Redis has been removed** from the architecture. Celery is expected to run
  with a RabbitMQ (or equivalent) broker and a Postgres result backend.
- All secrets belong on the backend. Never commit real keys to this repository.
