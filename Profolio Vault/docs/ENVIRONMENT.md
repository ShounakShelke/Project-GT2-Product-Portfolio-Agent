# ENVIRONMENT.md

**Path:** `docs\ENVIRONMENT.md`

# Profolio — Environment Variables Reference

> **Last Updated:** 2026-07-20  
> **Config Class:** `apps/backend/app/core/config.py` → `Settings`

---

## Overview

All environment variables are managed via `pydantic-settings`. The backend reads from:
1. `apps/backend/.env` (primary)
2. `.env` in the parent directory (fallback)
3. System environment variables (override)

---

## Quick Setup

```bash
cp apps/backend/.env.example apps/backend/.env
# Then edit apps/backend/.env with your values
```

---

## Complete Variable Reference

### Application

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `APP_NAME` | `"DRAF API"` | ❌ | Application name shown in FastAPI docs |
| `ENVIRONMENT` | `"development"` | ❌ | `"development"` or `"production"` |

---

### Database

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./draf_local.db` | ❌ | Primary SQLAlchemy DB URL |
| `SQLITE_FALLBACK_URL` | `sqlite+aiosqlite:///./draf_local.db` | ❌ | Fallback DB URL if primary fails |

**Notes:**
- For PostgreSQL: `postgresql+asyncpg://user:pass@host:5432/dbname`
- The SQLite file is created automatically on first run
- Never commit `draf_local.db` to version control (it contains scraped data)

**Security:** The database file contains OEM product intelligence — protect it like proprietary data.

**Example:**
```env
DATABASE_URL=sqlite+aiosqlite:///./draf_local.db
```

---

### Neo4j Knowledge Graph

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `NEO4J_URI` | `null` | ❌ | Neo4j Bolt URI. If not set, Neo4j is disabled |
| `NEO4J_USERNAME` | `null` | ❌ | Also accepted as `NEO4J_USER` |
| `NEO4J_PASSWORD` | `null` | ❌ | Neo4j authentication password |
| `NEO4J_DATABASE` | `"neo4j"` | ❌ | Target Neo4j database name |
| `NEO4J_MAX_CONNECTION_POOL_SIZE` | `50` | ❌ | Max concurrent Neo4j connections |
| `NEO4J_CONNECTION_TIMEOUT` | `10.0` | ❌ | Connection timeout in seconds |
| `GRAPH_QUERY_CACHE_TTL_SECONDS` | `300` | ❌ | Cache TTL for graph query results |
| `GRAPH_RETRY_ATTEMPTS` | `3` | ❌ | Retry attempts on Neo4j failure |
| `GRAPH_RETRY_BACKOFF_SECONDS` | `0.5` | ❌ | Backoff between retries |
| `GRAPH_DEFAULT_HOP_DEPTH` | `2` | ❌ | Default neighborhood traversal depth |
| `GRAPH_SYNC_STATE_PATH` | `app/storage/graph_sync_state.json` | ❌ | Path to graph sync state file |

**Notes:**
- If `NEO4J_URI` is not set, the system runs in **SQLite-only mode** — fully functional for all features except graph queries
- For local Neo4j Desktop: `NEO4J_URI=bolt://localhost:7687`
- For Neo4j AuraDB (cloud): `NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io`

**Security:** Never commit Neo4j credentials. Use environment secrets in CI/CD.

**Examples:**
```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_secure_password
NEO4J_DATABASE=neo4j
```

---

### LLM Providers

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `GEMINI_API_KEY` | `null` | ⚠️ Recommended | Google Gemini API key |
| `GROQ_API_KEY` | `null` | ❌ | Groq API key (LLM fallback) |
| `OPENAI_API_KEY` | `null` | ❌ | OpenAI key (not currently used) |
| `LLM_PRIMARY_PROVIDER` | `"gemini"` | ❌ | Primary LLM provider |
| `LLM_FALLBACK_PROVIDER` | `"groq"` | ❌ | Fallback LLM provider |
| `GEMINI_MODEL` | `"gemini-2.0-flash"` | ❌ | Gemini model variant |
| `GROQ_MODEL` | `"llama-3.3-70b-versatile"` | ❌ | Groq model variant |

**Notes:**
- `GEMINI_API_KEY` is the most important key — get it at [ai.google.dev](https://ai.google.dev)
- `GROQ_API_KEY` enables the fallback LLM — free tier available at [groq.com](https://console.groq.com)
- Without any LLM key, the system cannot generate research reports (pipeline fails at Stage 16)
- `MaxThinking` mode requires Gemini 2.0 Flash or later

**Security:** Never commit API keys. Add `.env` to `.gitignore` (already done).

**Available Gemini models:**
- `gemini-2.0-flash` (default, recommended)
- `gemini-2.0-flash-thinking-exp` (for MaxThinking)
- `gemini-1.5-pro`

**Examples:**
```env
GEMINI_API_KEY=AIzaSy...
GEMINI_MODEL=gemini-2.0-flash
GROQ_API_KEY=gsk_...
GROQ_MODEL=llama-3.3-70b-versatile
LLM_PRIMARY_PROVIDER=gemini
LLM_FALLBACK_PROVIDER=groq
```

---

### Search Providers

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `TAVILY_API_KEY` | `null` | ❌ | Tavily search API key |
| `FIRECRAWL_API_KEY` | `null` | ❌ | Firecrawl API key |
| `GOOGLE_CSE_API_KEY` | `null` | ❌ | Google Custom Search API key |
| `GOOGLE_CSE_ID` | `null` | ❌ | Google Custom Search Engine ID |
| `SEARCH_PRIMARY_PROVIDER` | `"tavily"` | ❌ | Primary web search provider |
| `SEARCH_SECONDARY_PROVIDER` | `"firecrawl"` | ❌ | Secondary web search provider |
| `ENABLE_LIVE_FETCH` | `false` | ❌ | Enable live web search during queries |
| `LIVE_PROVIDER_TIMEOUT` | `10.0` | ❌ | Timeout for live search requests (s) |
| `LIVE_SEARCH_RESULT_LIMIT` | `5` | ❌ | Max search results per live query |
| `IMAGE_SEARCH_RESULT_LIMIT` | `8` | ❌ | Max image search results |

**Notes:**
- `ENABLE_LIVE_FETCH=false` (default) means the system uses only its local SQLite cache — no live internet queries
- Set `ENABLE_LIVE_FETCH=true` in production for up-to-date intelligence
- Without search keys, the system still works using local data
- Tavily: [tavily.com](https://tavily.com) — generous free tier
- Firecrawl: [firecrawl.dev](https://firecrawl.dev) — free tier available

**Examples:**
```env
TAVILY_API_KEY=tvly-...
FIRECRAWL_API_KEY=fc-...
GOOGLE_CSE_API_KEY=AIzaSy...
GOOGLE_CSE_ID=017...
SEARCH_PRIMARY_PROVIDER=tavily
SEARCH_SECONDARY_PROVIDER=firecrawl
ENABLE_LIVE_FETCH=true
```

---

### Vision & Validation

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `ENABLE_GEMINI_VISION_VALIDATION` | `false` | ❌ | Use Gemini Vision to validate product images |

**Notes:**
- Image validation uses Gemini Vision API — only enable if you have sufficient quota
- Adds ~1-2 seconds per image to the pipeline

---

### Frontend & CORS

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `FRONTEND_ORIGIN` | `http://127.0.0.1:5173` | ❌ | Frontend URL for CORS allow-list |

**Notes:**
- The backend also allows `http://localhost:5173` and `http://127.0.0.1:5173` by default via `allow_origin_regex`
- For production, set this to your domain: `https://yourapp.com`

---

### Storage

| Variable | Default | Required | Description |
|----------|---------|----------|-------------|
| `STORAGE_ROOT` | `app/storage` | ❌ | Root path for file storage (embeddings, sync state) |
| `QDRANT_URL` | `http://localhost:6333` | ❌ | Qdrant URL (not currently active) |

---

## Minimal `.env` Template

```env
# ── REQUIRED FOR BASIC OPERATION ──
GEMINI_API_KEY=your_gemini_api_key_here

# ── RECOMMENDED ──
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
FIRECRAWL_API_KEY=your_firecrawl_api_key_here

# ── NEO4J (optional) ──
# NEO4J_URI=bolt://localhost:7687
# NEO4J_USERNAME=neo4j
# NEO4J_PASSWORD=your_neo4j_password

# ── SEARCH CONFIGURATION ──
SEARCH_PRIMARY_PROVIDER=tavily
SEARCH_SECONDARY_PROVIDER=firecrawl
LLM_PRIMARY_PROVIDER=gemini
LLM_FALLBACK_PROVIDER=groq
ENABLE_LIVE_FETCH=true

# ── LLM MODELS ──
GEMINI_MODEL=gemini-2.0-flash
GROQ_MODEL=llama-3.3-70b-versatile

# ── APPLICATION ──
ENVIRONMENT=development
FRONTEND_ORIGIN=http://127.0.0.1:5173
```

---

## Security Best Practices

1. **Never commit `.env`** — it is in `.gitignore` already
2. **Use GitHub Secrets** for CI/CD (`${{ secrets.GEMINI_API_KEY }}`)
3. **Rotate keys regularly** — especially if they appear in logs
4. **Audit `GET /health`** — it reports which providers are configured (but never exposes the keys themselves)
5. **Use least-privilege API keys** — restrict Gemini keys to specific projects
