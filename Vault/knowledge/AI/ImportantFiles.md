# ImportantFiles.md

**Path:** `knowledge\AI\ImportantFiles.md`

---
title: "Important Files"
created: 2026-07-20
tags: [files, codebase-map]
related: [FolderMap, SystemOverview]
---

# 📄 Important Files & Their Roles

## Backend Core Files

| File | Purpose | Priority |
|------|---------|----------|
| `apps/backend/app/main.py` | FastAPI app entrypoint, CORS, lifespan | 🔴 MUST READ |
| `apps/backend/app/api/routes.py` | All 27 API endpoints (504 lines) | 🔴 MUST READ |
| `apps/backend/app/core/config.py` | Pydantic Settings — all env vars | 🔴 MUST READ |
| `apps/backend/app/core/database.py` | SQLAlchemy async engine, init_db | 🔴 MUST READ |
| `apps/backend/app/agents/research_agent.py` | 16-stage `ResearchAgent` (32KB) | 🔴 MUST READ |
| `apps/backend/app/agents/query_router.py` | Intent classification, OEM detection | 🟡 IMPORTANT |
| `apps/backend/app/agents/report_agent.py` | Final report generation (41KB) | 🟡 IMPORTANT |
| `apps/backend/app/schemas/research.py` | All Pydantic schemas (363 lines) | 🔴 MUST READ |
| `apps/backend/app/schemas/enums.py` | Enums for query types, sources | 🟡 IMPORTANT |
| `apps/backend/app/models/knowledge.py` | All ORM models | 🔴 MUST READ |
| `apps/backend/app/services/portfolio_intelligence.py` | Portfolio generation (90KB!) | 🟡 IMPORTANT |
| `apps/backend/app/services/graph_service.py` | Neo4j driver wrapper | 🔴 MUST READ |
| `apps/backend/app/services/knowledge_graph.py` | Graph builder service | 🟡 IMPORTANT |
| `apps/backend/app/services/oem_registry.py` | OEM registry + alias map | 🟡 IMPORTANT |
| `apps/backend/app/retrieval/hybrid_retrieval.py` | Hybrid retrieval service | 🔴 MUST READ |
| `apps/backend/app/vector/vector_service.py` | sentence-transformers embeddings | 🟡 IMPORTANT |
| `apps/backend/app/ingestion/pipeline_runner.py` | Ingestion orchestrator | 🟡 IMPORTANT |
| `apps/backend/app/repositories/knowledge_repository.py` | DAO for knowledge | 🟡 IMPORTANT |

## Frontend Core Files

| File | Purpose | Priority |
|------|---------|----------|
| `apps/frontend/src/routes/__root.tsx` | Root layout, providers, sidebar | 🔴 MUST READ |
| `apps/frontend/src/routes/index.tsx` | Chat page — hero + conversation | 🔴 MUST READ |
| `apps/frontend/src/routeTree.gen.ts` | Auto-generated route tree | 🟡 IMPORTANT |
| `apps/frontend/src/lib/workspace-context.tsx` | Global state management | 🔴 MUST READ |
| `apps/frontend/src/lib/product-portfolio-api.ts` | Backend API client | 🔴 MUST READ |
| `apps/frontend/src/components/chat/Hero.tsx` | Landing page | 🟡 IMPORTANT |
| `apps/frontend/src/components/chat/ChatWindow.tsx` | Chat UI | 🟡 IMPORTANT |
| `apps/frontend/src/styles.css` | Design tokens, TailwindCSS | 🟡 IMPORTANT |
| `apps/frontend/package.json` | Dependencies | 🟡 IMPORTANT |

## Configuration Files

| File | Purpose | Priority |
|------|---------|----------|
| `apps/backend/pyproject.toml` | Python project config | 🟡 IMPORTANT |
| `apps/backend/requirements.txt` | pip fallback dependencies | 🟡 IMPORTANT |
| `apps/frontend/package.json` | npm dependencies | 🟡 IMPORTANT |
| `apps/backend/Dockerfile` | Backend container | 🟡 IMPORTANT |
| `apps/frontend/Dockerfile` | Frontend container | 🟡 IMPORTANT |
| `deploy/docker-compose.yml` | Multi-service orchestration | 🟡 IMPORTANT |
| `.gitignore` | Git ignore rules | 🟢 NICE TO KNOW |

## Database Schema Files

| File | Purpose | Priority |
|------|---------|----------|
| `apps/backend/app/models/knowledge.py` | Complete ORM models (30+ tables) | 🔴 MUST READ |
| `apps/backend/crawler/schema.sql` | Crawler SQLite schema | 🟡 IMPORTANT |
| `data/schema.sql` | Canonical schema | 🟡 IMPORTANT |
| `data/Company_Product_Details_KG.json` | Product knowledge graph dataset | 🟡 IMPORTANT |
| `apps/backend/draf_local.db` | SQLite database (21MB) | 🟢 NICE TO KNOW |

## Related Documents

- [[knowledge/AI/FolderMap|Folder Map]]
- [[knowledge/AI/SystemOverview|System Overview]]
- [[knowledge/AI/DependencyMap|Dependency Map]]

