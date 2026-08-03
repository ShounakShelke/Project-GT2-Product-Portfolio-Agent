# FolderMap.md

**Path:** `knowledge\AI\FolderMap.md`

---
title: "Folder Map"
created: 2026-07-20
tags: [folders, structure, codebase-map]
related: [ImportantFiles, SystemOverview]
---

# 📁 Folder Structure Map

## Root Level

```
Project Profolio/
├── apps/               ← Application code (backend + frontend)
├── docs/               ← All project documentation
├── config/             ← Project-level configuration
├── scripts/            ← Utility scripts
├── tests/              ← Integration tests
├── deploy/             ← Docker & CI/CD configs
├── data/               ← Shared data files
├── assets/             ← Images and media
├── archive/            ← Archived legacy files
├── logs/               ← Runtime logs
├── knowledge/          ← 🔥 Obsidian Knowledge Vault (NEW)
├── .vscode/            ← Editor configuration
├── .gitignore          ← Git ignore rules
├── README.md           ← Project readme
├── run.bat             ← Windows launcher
├── run.sh              ← Linux launcher
├── run.ps1             ← PowerShell launcher
└── LICENSE             ← MIT license
```

## Backend (`apps/backend/`)

```
apps/backend/
├── app/
│   ├── main.py           ← FastAPI entrypoint
│   ├── api/
│   │   └── routes.py     ← All 27 API endpoints
│   ├── agents/           ← 18 agent modules
│   ├── core/             ← Config, database, chatbot manager
│   ├── services/         ← 30+ service modules
│   ├── schemas/          ← Pydantic models
│   ├── models/           ← SQLAlchemy ORM models
│   ├── ingestion/        ← Pipeline runner, scheduler
│   ├── retrieval/        ← Hybrid retrieval
│   ├── vector/           ← Vector store
│   ├── rag/              ← RAG modules
│   ├── repositories/     ← DAO layer
│   ├── data/             ← Data files
│   ├── storage/          ← Runtime storage
│   ├── config/           ← Config files
│   ├── tasks/            ← Background tasks
│   ├── extractors/       ← Specialized extractors
│   ├── pipelines/        ← Pipeline definitions
│   └── utils/            ← Utilities
├── Chatbot_v2/           ← Chatbot V2 (separate system)
├── crawler/              ← Web crawler module
├── alembic/              ← DB migrations
├── tests/                ← Test suite
├── scripts/              ← Utility scripts
├── pyproject.toml        ← Python config
├── Dockerfile            ← Container definition
├── requirements.txt      ← Dependencies
└── draf_local.db         ← SQLite database
```

## Frontend (`apps/frontend/`)

```
apps/frontend/
├── src/
│   ├── routes/           ← 7 pages (file-based routing)
│   │   ├── __root.tsx    ← Root layout
│   │   ├── index.tsx     ← Chat page
│   │   ├── portfolio.tsx ← Portfolio generator
│   │   ├── knowledge-graph.tsx ← Graph explorer
│   │   ├── settings.tsx  ← Settings
│   │   ├── about.tsx     ← About page
│   │   └── test-center.tsx ← Testing UI
│   ├── components/
│   │   ├── chat/         ← Chat components
│   │   ├── ui/           ← shadcn/ui components (~40 files)
│   │   ├── app-sidebar.tsx
│   │   └── ChatLayout.tsx
│   ├── lib/              ← API client, context, utils
│   ├── hooks/            ← Custom hooks
│   ├── data/             ← Static data
│   └── styles.css        ← Global styles
├── Dockerfile
├── package.json
└── vite.config.ts
```

## Key Directories by Purpose

| Directory | Purpose | Contains |
|-----------|---------|----------|
| `apps/backend/app/agents/` | All agentic pipeline modules | 18 agent modules |
| `apps/backend/app/services/` | Business logic services | 30+ service modules |
| `apps/backend/app/api/` | API layer | 27 endpoint handlers |
| `apps/backend/app/models/` | Database models | 30+ ORM tables |
| `apps/backend/app/schemas/` | API schemas | Pydantic models + enums |
| `apps/frontend/src/routes/` | Application pages | 7 route files |
| `apps/frontend/src/components/` | UI components | 40+ component files |
| `docs/` | Documentation | 20+ markdown files |
| `archive/` | Legacy code | Archived modules |

## Related Documents

- [[knowledge/AI/ImportantFiles|Important Files]]
- [[knowledge/Architecture/FolderArchitecture|Folder Architecture]]
- [[knowledge/INDEX|Full Index]]

