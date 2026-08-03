# FOLDER_STRUCTURE.md

**Path:** `docs\FOLDER_STRUCTURE.md`

# Profolio — Folder Structure Reference

> **Project:** Deep Research Product Portfolio Agent  
> **Root:** `Project Profolio/`  
> **Last Updated:** 2026-07-20

---

## Complete Folder Tree

```
Project Profolio/
│
├── README.md                          # Project landing page
├── CHANGELOG.md                       # Version history
├── FINAL_PROJECT_REPORT.md            # Executive summary report
├── LICENSE                            # MIT license
├── run.bat                            # Windows one-click launcher
├── run.ps1                            # PowerShell launcher
├── run.sh                             # Linux/Mac launcher
├── .env                               # Root-level env (shared)
├── .gitignore                         # Git ignore rules
├── draf_local.db                      # Root SQLite snapshot (dev artifact)
│
├── apps/                              # Application code
│   ├── backend/                       # FastAPI Python backend
│   │   ├── app/                       # Main application package
│   │   │   ├── __init__.py
│   │   │   ├── main.py                # FastAPI app entrypoint, CORS, lifespan
│   │   │   ├── api.py                 # Legacy API shim (compatibility)
│   │   │   │
│   │   │   ├── agents/                # Agentic pipeline modules
│   │   │   │   ├── research_agent.py  # 16-stage orchestrator (main agent)
│   │   │   │   ├── query_router.py    # Intent classification, OEM detection
│   │   │   │   ├── planner.py         # Research plan generation
│   │   │   │   ├── discovery.py       # Source URL discovery
│   │   │   │   ├── reader.py          # PDF + web page readers
│   │   │   │   ├── extraction.py      # LLM-based fact extraction
│   │   │   │   ├── recovery.py        # Field recovery orchestrator
│   │   │   │   ├── gvw_recovery.py    # GVW/payload heuristic recovery
│   │   │   │   ├── validation.py      # Fact validation, bounds checking
│   │   │   │   ├── conflict_resolution.py  # Multi-source conflict resolver
│   │   │   │   ├── competitive_analysis.py # Competitive benchmarking
│   │   │   │   ├── procurement_analysis.py # Procurement scoring
│   │   │   │   ├── decision.py        # Decision synthesis agent
│   │   │   │   ├── report_agent.py    # Final report generation (41KB)
│   │   │   │   ├── response_style.py  # Response style classifier
│   │   │   │   ├── upcoming_model.py  # Upcoming vehicle detection
│   │   │   │   ├── image_agents.py    # Image intelligence
│   │   │   │   ├── oem_discovery_agent.py  # OEM entity extraction
│   │   │   │   ├── crawler_agent.py   # Web crawler orchestrator
│   │   │   │   ├── portfolio_v2_agent.py   # Portfolio V2 pipeline
│   │   │   │   └── product_validation.py   # Product-level validation
│   │   │   │
│   │   │   ├── api/                   # API layer
│   │   │   │   ├── __init__.py
│   │   │   │   └── routes.py          # All 27 API endpoints (504 lines)
│   │   │   │
│   │   │   ├── core/                  # Core infrastructure
│   │   │   │   ├── config.py          # Pydantic Settings (env vars)
│   │   │   │   ├── database.py        # SQLAlchemy async engine + init_db
│   │   │   │   └── chatbot_manager.py # Chatbot session management
│   │   │   │
│   │   │   ├── services/              # Business logic services
│   │   │   │   ├── portfolio_intelligence.py  # Main portfolio service (90KB!)
│   │   │   │   ├── portfolio_docx.py  # DOCX generation (38KB)
│   │   │   │   ├── knowledge_graph.py # Knowledge graph builder
│   │   │   │   ├── graph_service.py   # Neo4j driver wrapper
│   │   │   │   ├── graph_repository.py # Neo4j query repository
│   │   │   │   ├── graph_sync.py      # SQLite→Neo4j sync service
│   │   │   │   ├── graph_ingestion.py # Bulk graph ingestion
│   │   │   │   ├── graph_retriever.py # Graph-based retrieval
│   │   │   │   ├── live_research.py   # Live LLM answer generation
│   │   │   │   ├── catalog.py         # Product + source catalog (24KB)
│   │   │   │   ├── oem_registry.py    # OEM registry + alias map
│   │   │   │   ├── oem_coverage.py    # OEM coverage matrix
│   │   │   │   ├── oem_router.py      # OEM-specific routing
│   │   │   │   ├── product_registry.py # Product registry service (29KB)
│   │   │   │   ├── testing_docx.py    # Test results DOCX builder
│   │   │   │   ├── comparative_intelligence.py # Cross-OEM comparison
│   │   │   │   ├── image_intelligence.py # Image scraping + validation
│   │   │   │   ├── vehicle_classifier.py # Vehicle type classification
│   │   │   │   ├── source_cache.py    # Source caching layer
│   │   │   │   ├── sync_service.py    # Generic sync service
│   │   │   │   ├── synchronization.py # Data synchronization
│   │   │   │   ├── storage_service.py # File storage service
│   │   │   │   ├── range_formatter.py # Range string formatting
│   │   │   │   ├── zero_placeholder_policy.py # Zero-value filtering
│   │   │   │   ├── placeholder_number_extractor.py
│   │   │   │   ├── registry_evidence.py # Evidence tracking
│   │   │   │   ├── portfolio_analysis.py # Portfolio analytics
│   │   │   │   ├── validation/        # Validation sub-services
│   │   │   │   ├── recovery/          # Recovery sub-services
│   │   │   │   │   └── enhanced_pipeline.py
│   │   │   │   ├── agents/            # Service-level agents
│   │   │   │   └── graph/             # Graph sub-services
│   │   │   │
│   │   │   ├── schemas/               # Pydantic data models
│   │   │   │   ├── research.py        # QueryRequest, AgentReport, PortfolioVehicle, etc.
│   │   │   │   └── enums.py           # QueryType, SourceType, SourceLevel, etc.
│   │   │   │
│   │   │   ├── models/                # SQLAlchemy ORM models
│   │   │   ├── ingestion/             # Data ingestion pipeline
│   │   │   │   ├── pipeline_runner.py # Ingestion orchestrator
│   │   │   │   ├── scheduler.py       # Continuous ingestion scheduler
│   │   │   │   └── framework.py       # Ingestion framework base
│   │   │   │
│   │   │   ├── retrieval/             # Retrieval services
│   │   │   │   └── hybrid_retrieval.py # Vector + Graph + Structured fusion
│   │   │   │
│   │   │   ├── vector/                # Vector store
│   │   │   │   └── vector_service.py  # sentence-transformers embeddings
│   │   │   │
│   │   │   ├── rag/                   # RAG modules
│   │   │   ├── repositories/          # Data access layer
│   │   │   │   └── knowledge_repository.py
│   │   │   │
│   │   │   ├── data/                  # Backend data files
│   │   │   ├── storage/               # Runtime storage (embeddings, sync state)
│   │   │   ├── config/                # App-level config files
│   │   │   ├── tasks/                 # Background tasks
│   │   │   ├── extractors/            # Specialized extractors
│   │   │   ├── pipelines/             # Pipeline definitions
│   │   │   └── utils/                 # Utility functions
│   │   │
│   │   ├── Chatbot_v2/                # Chatbot V2 implementation
│   │   ├── backend/                   # Legacy backend reference
│   │   ├── crawler/                   # Web crawler module
│   │   ├── data/                      # Backend data directory
│   │   ├── alembic/                   # Database migrations
│   │   ├── tests/                     # Backend test suite
│   │   ├── scripts/                   # Backend utility scripts
│   │   ├── .env                       # Backend environment variables
│   │   ├── .env.example               # Environment template
│   │   ├── pyproject.toml             # Python project config (uv/ruff)
│   │   ├── requirements.txt           # pip fallback requirements
│   │   ├── Dockerfile                 # Backend container definition
│   │   ├── alembic.ini                # Alembic migration config
│   │   ├── gen_portfolios.py          # Portfolio batch generator
│   │   ├── audit_runner.py            # Audit suite runner
│   │   ├── draf_local.db              # SQLite database (21MB)
│   │   ├── TataMotors_Portfolio.md    # Pre-generated Tata portfolio
│   │   └── BharatBenz_Portfolio.md    # Pre-generated BharatBenz portfolio
│   │
│   └── frontend/                      # React + Vite frontend
│       ├── src/
│       │   ├── routes/                # TanStack Router file-based routes
│       │   │   ├── __root.tsx         # Root layout, providers, sidebar
│       │   │   ├── index.tsx          # / — Chat page (hero + conversation)
│       │   │   ├── portfolio.tsx      # /portfolio — DOCX generator
│       │   │   ├── knowledge-graph.tsx # /knowledge-graph — Cypher explorer
│       │   │   ├── settings.tsx       # /settings — Configuration
│       │   │   ├── about.tsx          # /about — Architecture info
│       │   │   ├── test-center.tsx    # /test-center — Testing UI
│       │   │   └── sitemap[.]xml.ts   # Sitemap generation
│       │   │
│       │   ├── components/
│       │   │   ├── chat/
│       │   │   │   ├── Hero.tsx       # Landing page with suggested prompts
│       │   │   │   ├── ChatInput.tsx  # Message composer component
│       │   │   │   ├── ChatWindow.tsx # Full chat UI with messages
│       │   │   │   ├── ConversationView.tsx # Conversation renderer
│       │   │   │   └── ModelSelector.tsx # V1/V2 + MaxThinking selector
│       │   │   ├── app-sidebar.tsx    # Navigation sidebar
│       │   │   ├── ChatLayout.tsx     # Chat layout wrapper
│       │   │   └── ui/                # shadcn/ui components
│       │   │
│       │   ├── lib/
│       │   │   ├── workspace-context.tsx # Global state (messages, streaming)
│       │   │   ├── product-portfolio-api.ts # Backend API client
│       │   │   └── utils.ts           # Utility functions (cn, etc.)
│       │   │
│       │   ├── hooks/                 # Custom React hooks
│       │   ├── data/                  # Frontend static data
│       │   ├── assets/                # Images, icons
│       │   ├── styles.css             # Global CSS + design tokens
│       │   ├── router.tsx             # Router configuration
│       │   ├── routeTree.gen.ts       # Auto-generated route tree
│       │   ├── server.ts              # SSR server (Vite)
│       │   ├── start.ts               # App entry point
│       │   └── vite-env.d.ts          # Vite type declarations
│       │
│       ├── package.json               # npm dependencies
│       ├── vite.config.ts             # Vite configuration
│       ├── tsconfig.json              # TypeScript configuration
│       ├── eslint.config.js           # ESLint rules
│       ├── components.json            # shadcn/ui config
│       └── Dockerfile                 # Frontend container
│
├── docs/                              # All project documentation
│   ├── MASTER_DOCUMENTATION.md        # Complete technical reference
│   ├── ARCHITECTURE.md                # Architecture + diagrams
│   ├── API_REFERENCE.md               # All 27 API endpoints
│   ├── DATABASE_SCHEMA.md             # SQLite + Neo4j schemas
│   ├── DEPLOYMENT.md                  # Deployment guide
│   ├── ENVIRONMENT.md                 # Environment variables
│   ├── SECURITY.md                    # Security review
│   ├── PERFORMANCE.md                 # Performance analysis
│   ├── TEST_REPORT.md                 # Test results
│   ├── BUG_FIX_REPORT.md             # Bug fixes
│   ├── TROUBLESHOOTING.md             # Common issues
│   ├── demo.md                        # Demo script
│   ├── ROADMAP.md                     # Future plans
│   ├── CONTRIBUTING.md                # Developer guide
│   ├── LICENSE_NOTES.md               # Third-party licenses
│   ├── REFACTOR_SUMMARY.md            # Refactoring summary
│   ├── archive_manifest.md            # Archive inventory
│   ├── SYSTEM_DESIGN.md               # Legacy system design
│   ├── CHATBOT_ARCHITECTURE.md        # Chatbot design
│   ├── PROJECT_OVERVIEW.md            # Legacy overview
│   └── ... (other legacy docs)
│
├── config/                            # Project-level configuration
├── scripts/                           # Utility and maintenance scripts
├── tests/                             # Top-level integration tests
├── deploy/                            # Docker Compose, CI/CD
├── data/                              # Shared data files
├── assets/                            # Shared images and media
├── shared/                            # Shared utilities
├── logs/                              # Runtime logs
├── app/                               # App-level storage
│   └── storage/                       # Embeddings, graph sync state
└── archive/                           # Archived / legacy files
```

---

## Purpose of Every Folder

| Folder | Purpose |
|--------|---------|
| `apps/backend/` | FastAPI Python backend — the intelligence engine |
| `apps/backend/app/agents/` | Every agentic module in the 16-stage pipeline |
| `apps/backend/app/api/` | FastAPI route definitions (all 27 endpoints) |
| `apps/backend/app/core/` | Infrastructure: settings, DB engine, chatbot manager |
| `apps/backend/app/services/` | Business logic layer, 30+ service modules |
| `apps/backend/app/schemas/` | Pydantic data models for API request/response |
| `apps/backend/app/models/` | SQLAlchemy ORM models for SQLite tables |
| `apps/backend/app/ingestion/` | Ingestion pipeline runner, scheduler, framework |
| `apps/backend/app/retrieval/` | Hybrid retrieval (vector + graph + structured) |
| `apps/backend/app/vector/` | Local sentence-transformers vector store |
| `apps/backend/app/rag/` | RAG-specific modules |
| `apps/backend/app/repositories/` | Database access objects (DAO pattern) |
| `apps/backend/app/storage/` | Runtime file storage (embeddings, sync state) |
| `apps/backend/tests/` | pytest test suite for backend |
| `apps/frontend/src/routes/` | TanStack Router pages (file-based routing) |
| `apps/frontend/src/components/` | React UI components |
| `apps/frontend/src/lib/` | API client, workspace context, utilities |
| `apps/frontend/src/hooks/` | Custom React hooks |
| `docs/` | All project documentation (master source) |
| `config/` | Project-level YAML/TOML configuration files |
| `scripts/` | Maintenance, migration, and utility scripts |
| `deploy/` | Docker Compose, Nginx configs, CI/CD workflows |
| `data/` | Taxonomy JSON, canonical product data, seeds |
| `assets/` | Architecture diagrams, screenshots, media |
| `archive/` | Safely archived legacy files (do not delete without review) |
| `logs/` | Runtime application logs |

---

## Key File Purposes

| File | Purpose |
|------|---------|
| `apps/backend/app/main.py` | FastAPI app instance, CORS middleware, DB lifespan |
| `apps/backend/app/api/routes.py` | All 27 API route handlers |
| `apps/backend/app/core/config.py` | `Settings` class (pydantic-settings) — all env vars |
| `apps/backend/app/core/database.py` | SQLAlchemy async engine, `get_session`, `init_db` |
| `apps/backend/app/agents/research_agent.py` | The 16-stage `ResearchAgent` (32KB) |
| `apps/backend/app/agents/report_agent.py` | Final report generation (41KB) |
| `apps/backend/app/services/portfolio_intelligence.py` | Portfolio generation service (90KB!) |
| `apps/backend/app/services/catalog.py` | Product + source catalog registry (24KB) |
| `apps/backend/app/services/graph_service.py` | Neo4j driver wrapper |
| `apps/backend/app/schemas/research.py` | All Pydantic schemas (363 lines) |
| `apps/backend/draf_local.db` | SQLite database — the knowledge cache |
| `apps/frontend/src/routes/index.tsx` | Chat page — hero + conversation layout |
| `apps/frontend/src/components/chat/Hero.tsx` | Landing page with suggested prompts |
| `apps/frontend/src/lib/workspace-context.tsx` | Global state: messages, streaming, version |
| `apps/frontend/src/styles.css` | Design tokens, TailwindCSS v4 theme |
| `run.bat` | Windows one-click launcher |

---

## Import Relationships

```mermaid
graph LR
    main --> routes
    routes --> research_agent
    routes --> portfolio_intelligence
    routes --> graph_service
    routes --> oem_coverage
    research_agent --> query_router
    research_agent --> planner
    research_agent --> discovery
    research_agent --> reader
    research_agent --> extraction
    research_agent --> recovery
    research_agent --> validation
    research_agent --> conflict_resolution
    research_agent --> competitive_analysis
    research_agent --> report_agent
    research_agent --> live_research
    research_agent --> hybrid_retrieval
    research_agent --> knowledge_graph
    hybrid_retrieval --> vector_service
    hybrid_retrieval --> graph_service
```

---

## Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| Python modules | `snake_case.py` | `portfolio_intelligence.py` |
| Python classes | `PascalCase` | `ResearchAgent`, `GraphService` |
| Python functions | `snake_case` | `get_session`, `run_ingestion` |
| TypeScript files | `PascalCase.tsx` or `kebab-case.ts` | `Hero.tsx`, `workspace-context.tsx` |
| React components | `PascalCase` | `ChatWindow`, `ModelSelector` |
| API routes | `kebab-case` | `/portfolio/docx`, `/admin/oem-coverage` |
| Environment vars | `UPPER_SNAKE_CASE` | `GEMINI_API_KEY` |
| Database tables | `snake_case` | `product_registry`, `review_queue` |
| Neo4j nodes | `PascalCase` | `OEM`, `Product`, `Category` |
| Neo4j relationships | `UPPER_SNAKE_CASE` | `MAKES`, `COMPETES_WITH` |

---

## Development Workflow

```
1. Feature branch from develop:  git checkout -b feature/your-feature
2. Make changes
3. Run backend tests:            cd apps/backend && uv run pytest -q
4. Run frontend build check:     cd apps/frontend && npm run build
5. Update documentation in docs/
6. Commit using Conventional Commits: feat: add OEM image scraping
7. Pull Request to develop
8. Merge to main after review
```

---

## Archive Policy

- Files are **never deleted outright** — they are moved to `archive/`
- Archive is organized by category: `archive/old_backend/`, `archive/legacy_docs/`, etc.
- See `docs/archive_manifest.md` for a full inventory with safe-to-delete assessments
- An archived file may be restored by moving it back to its original path and updating imports
