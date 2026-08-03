# DEPLOYMENT.md

**Path:** `docs\DEPLOYMENT.md`

# Profolio — Deployment Guide

> **Last Updated:** 2026-07-20

---

## Overview

Profolio can be deployed in three modes:
1. **Local Development** — fastest startup, for development and demo
2. **Production (manual)** — hardened configuration, reverse proxy
3. **Docker / Docker Compose** — containerized, portable deployment

---

## Prerequisites

| Tool | Minimum Version | Install |
|------|----------------|---------|
| Python | 3.11+ | [python.org](https://python.org) |
| Node.js | 18+ | [nodejs.org](https://nodejs.org) |
| uv | latest | `pip install uv` |
| Neo4j Desktop | 5.x | Optional — [neo4j.com](https://neo4j.com/download) |
| Docker | 24+ | Optional — [docker.com](https://docker.com) |

---

## 1. Local Development

### Step 1 — Clone / Unzip
```bash
cd "Tata Motors Digital AI Labs/Project Profolio"
```

### Step 2 — Configure Environment
```bash
# Copy the template
cp apps/backend/.env.example apps/backend/.env

# Edit with your API keys
# Minimum required:
GEMINI_API_KEY=your_gemini_key
# Optional for live search:
TAVILY_API_KEY=your_tavily_key
GROQ_API_KEY=your_groq_key
```

### Step 3 — One-Click Launch (Windows)
```bat
run.bat
```

This script:
1. Checks Node.js and Python installations
2. Runs `uv sync` (backend dependencies)
3. Runs `npm install` (frontend dependencies)
4. Starts backend on port 8000 in a new terminal window
5. Starts frontend on port 5173 in a new terminal window
6. Polls health endpoint until backend is ready
7. Opens browser at http://localhost:5173

### Step 3 (Linux/Mac)
```bash
chmod +x run.sh
./run.sh
```

### Step 3 (PowerShell)
```powershell
.\run.ps1
```

### Manual Backend Start
```bash
cd apps/backend
uv sync
uv run python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Manual Frontend Start
```bash
cd apps/frontend
npm install
npm run dev
```

### Verify
```bash
curl http://localhost:8000/health
# Expected: {"status": "ok", ...}
```

---

## 2. Production Deployment

### Backend (Production)
```bash
cd apps/backend
uv sync --no-dev
uv run python -m uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --log-level info \
  --access-log
```

### Frontend (Production Build)
```bash
cd apps/frontend
npm install
npm run build
# Output: apps/frontend/.output/
```

Serve the built frontend with:
- **Nginx**: point root to `apps/frontend/.output/`
- **Node server**: `node .output/server/index.mjs`

### Nginx Config (example)
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        proxy_pass http://localhost:5173;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        # Disable buffering for streaming
        proxy_buffering off;
        proxy_read_timeout 300s;
    }
}
```

---

## 3. Docker

### Backend Dockerfile
```dockerfile
# apps/backend/Dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN pip install uv
COPY pyproject.toml uv.lock ./
RUN uv sync --no-dev
COPY . .
EXPOSE 8000
CMD ["uv", "run", "python", "-m", "uvicorn", "app.main:app", \
     "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile
```dockerfile
# apps/frontend/Dockerfile
FROM node:18-slim AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:18-slim
WORKDIR /app
COPY --from=builder /app/.output ./.output
EXPOSE 3000
CMD ["node", ".output/server/index.mjs"]
```

### Build Images
```bash
# Backend
docker build -t gt2-backend:latest ./apps/backend

# Frontend
docker build -t gt2-frontend:latest ./apps/frontend
```

### Run Containers
```bash
# Backend
docker run -d \
  --name gt2-backend \
  -p 8000:8000 \
  --env-file apps/backend/.env \
  -v $(pwd)/apps/backend/draf_local.db:/app/draf_local.db \
  gt2-backend:latest

# Frontend
docker run -d \
  --name gt2-frontend \
  -p 3000:3000 \
  -e VITE_API_URL=http://localhost:8000 \
  gt2-frontend:latest
```

---

## 4. Docker Compose

Create `deploy/docker-compose.yml`:

```yaml
version: "3.9"

services:
  backend:
    build:
      context: ../apps/backend
      dockerfile: Dockerfile
    container_name: gt2-backend
    ports:
      - "8000:8000"
    env_file:
      - ../apps/backend/.env
    volumes:
      - backend-db:/app/draf_local.db
      - backend-storage:/app/app/storage
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build:
      context: ../apps/frontend
      dockerfile: Dockerfile
    container_name: gt2-frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://backend:8000
    depends_on:
      backend:
        condition: service_healthy
    restart: unless-stopped

  neo4j:
    image: neo4j:5.20
    container_name: gt2-neo4j
    ports:
      - "7474:7474"   # Browser
      - "7687:7687"   # Bolt
    environment:
      - NEO4J_AUTH=neo4j/your_password
      - NEO4J_dbms_memory_heap_maxSize=2G
    volumes:
      - neo4j-data:/data
    restart: unless-stopped

volumes:
  backend-db:
  backend-storage:
  neo4j-data:
```

```bash
# Start all services
docker compose -f deploy/docker-compose.yml up -d

# View logs
docker compose -f deploy/docker-compose.yml logs -f backend

# Stop all services
docker compose -f deploy/docker-compose.yml down
```

---

## 5. GitHub Actions CI/CD

Create `.github/workflows/ci.yml`:

```yaml
name: Profolio CI/CD

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  backend-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - name: Install dependencies
        run: cd apps/backend && uv sync
      - name: Run tests
        run: cd apps/backend && uv run pytest -q
        env:
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}

  frontend-build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 18
      - name: Install dependencies
        run: cd apps/frontend && npm ci
      - name: Build
        run: cd apps/frontend && npm run build

  docker-build:
    needs: [backend-test, frontend-build]
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4
      - name: Build backend image
        run: docker build -t gt2-backend:${{ github.sha }} ./apps/backend
      - name: Build frontend image
        run: docker build -t gt2-frontend:${{ github.sha }} ./apps/frontend
```

---

## 6. Environment Variables

See [`docs/ENVIRONMENT.md`](ENVIRONMENT.md) for the complete reference.

**Minimum required for basic operation:**
```env
GEMINI_API_KEY=your_key_here
DATABASE_URL=sqlite+aiosqlite:///./draf_local.db
```

**Recommended for full functionality:**
```env
GEMINI_API_KEY=your_key
GROQ_API_KEY=your_key
TAVILY_API_KEY=your_key
FIRECRAWL_API_KEY=your_key
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
ENABLE_LIVE_FETCH=true
```

---

## 7. Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Neo4j health (if configured)
curl http://localhost:8000/graph/health

# Frontend (check for HTTP 200)
curl -I http://localhost:5173
```

---

## 8. Monitoring

### Backend Logs
- Uvicorn access logs: stdout
- Application logs: stdout (structured JSON recommended for production)
- Error tracking: capture stderr

### SQLite Monitoring
```bash
# Check database size
ls -lh apps/backend/draf_local.db

# Check table sizes
sqlite3 apps/backend/draf_local.db "SELECT name, count(*) FROM sqlite_master WHERE type='table' GROUP BY name;"
```

### Neo4j Monitoring
- Neo4j Browser: http://localhost:7474
- Memory usage: `CALL dbms.queryJmx('org.neo4j:instance=kernel#0,name=Memory Mapping')`

---

## 9. Scaling

| Component | Scaling Strategy |
|-----------|----------------|
| Backend | Multiple uvicorn workers (`--workers N`) or Kubernetes replicas |
| SQLite | Upgrade to PostgreSQL for concurrent write workloads |
| Neo4j | Neo4j Enterprise cluster for HA |
| Vector Store | Migrate to Qdrant/Pinecone for >100k documents |
| LLM | Load balance across multiple Gemini API keys |

---

## 10. Deployment Checklist

- [ ] API keys configured in `.env`
- [ ] `ENABLE_LIVE_FETCH=true` for production
- [ ] Neo4j connected and graph synced (`POST /graph/sync`)
- [ ] Backend health returns `"status": "ok"`
- [ ] All providers show `Configured: true` in health response
- [ ] Frontend builds without TypeScript errors (`npm run build`)
- [ ] SQLite database backed up
- [ ] Nginx/reverse proxy configured (production)
- [ ] CORS origins updated for production domain
- [ ] Log rotation configured
- [ ] Docker health checks passing (if using Docker)

---

## 11. Rollback Strategy

```bash
# Rollback SQLite to last backup
cp backup/draf_local_YYYYMMDD.db apps/backend/draf_local.db

# Rollback Alembic migration
cd apps/backend
uv run alembic downgrade -1

# Rollback Docker deployment
docker compose -f deploy/docker-compose.yml down
docker compose -f deploy/docker-compose.yml up -d --scale backend=0
docker tag gt2-backend:PREVIOUS_SHA gt2-backend:latest
docker compose -f deploy/docker-compose.yml up -d
```
