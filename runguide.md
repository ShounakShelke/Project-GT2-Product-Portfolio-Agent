# Run Guide

## Docker

```bash
docker compose up --build
```

Services:

- Backend: http://127.0.0.1:8000
- PostgreSQL: localhost:5432
- Qdrant: http://127.0.0.1:6333

## Backend Local

```bash
cd backend
uv pip install -e ".[test]"
uvicorn app.main:app --reload --port 8000
```

## Frontend Local

```bash
cd frontend
npm install
$env:VITE_MAC_API_URL="http://127.0.0.1:8000"
npm run dev -- --host 127.0.0.1 --port 5173
```

## Tests

```bash
cd backend
pytest --cov=app
```

## Troubleshooting

- If PostgreSQL is unavailable, set `DATABASE_URL=sqlite+aiosqlite:///./mac_local.db` for local demo fallback.
- If `OPENAI_API_KEY` is missing, deterministic extraction still supports the required MVP queries.
- If live OEM pages block requests, the official seeded source pack is used.
