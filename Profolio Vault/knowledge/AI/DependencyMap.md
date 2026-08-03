# DependencyMap.md

**Path:** `knowledge\AI\DependencyMap.md`

---
title: "Dependency Map"
created: 2026-07-20
tags: [dependencies, architecture]
related: [TechStack, SystemOverview, ImportantFiles]
---

# 🔗 Dependency Map

## Backend Python Dependencies

### Core Framework
```
fastapi>=0.115.0      → API framework
uvicorn[standard]     → ASGI server
pydantic>=2.8.0       → Data validation
pydantic-settings>=2.4.0 → Env management
```

### Database
```
sqlalchemy[asyncio]>=2.0.30  → ORM
asyncpg>=0.29.0              → PostgreSQL driver
aiosqlite>=0.20.0            → SQLite async driver
alembic>=1.13.2              → Migrations
neo4j>=5.25.0                → Graph database driver
qdrant-client>=1.10.1        → Vector database
```

### AI / LLM
```
openai>=1.40.0        → OpenAI/Gemini API
langchain>=0.2.11      → LLM framework
llama-index>=0.10.59   → RAG framework
google-genai           → Gemini SDK (Chatbot V2)
groq                   → Groq SDK (Chatbot V2)
```

### Web / Scraping
```
httpx>=0.27.0          → HTTP client
beautifulsoup4>=4.12.3 → HTML parsing
pymupdf>=1.24.7        → PDF processing
crawlee>=0.3.1         → Web crawling
playwright>=1.45.0     → Browser automation
```

### Document Generation
```
python-docx>=1.1.2     → DOCX generation
pillow>=10.0.0         → Image processing
```

### Testing
```
pytest>=8.3.0
pytest-asyncio>=0.23.8
pytest-cov>=5.0.0
```

## Frontend Dependencies

### Core
```
react 19               → UI framework
react-dom 19           → DOM rendering
@tanstack/react-query  → Data fetching
@tanstack/react-router → Routing
@tanstack/react-start  → SSR framework
```

### UI / Styling
```
tailwindcss v4         → CSS framework
framer-motion          → Animations
@radix-ui/*            → Headless UI primitives
shadcn/ui              → Component library
recharts               → Charts
react-force-graph-2d   → Graph visualization
reactflow              → Flow diagrams
```

### Utilities
```
zod                    → Schema validation
react-hook-form        → Form management
date-fns               → Date utilities
sonner                 → Toast notifications
lucide-react           → Icons
react-markdown         → Markdown rendering
remark-gfm             → GitHub-flavored markdown
```

## External Services

```
Tavily API             → Primary web search
Firecrawl API          → Secondary web search
Google Custom Search   → Tertiary web search
Gemini API             → Primary LLM (Gemini 2.0 Flash)
Groq API               → Fallback LLM (LLaMA 3.3-70b)
Neo4j Database         → Knowledge graph
Qdrant                 → Vector store
```

## Architecture Dependency Flow

```mermaid
graph TD
    FE[React Frontend] --> BE[FastAPI Backend]
    BE --> SQ[SQLite Cache]
    BE --> N4J[Neo4j Knowledge Graph]
    BE --> VC[Vector Store]
    BE --> LLM[LLM Router]
    BE --> SR[Search Router]
    LLM --> GM[Gemini 2.0 Flash]
    LLM --> GR[Groq LLaMA 3.3]
    SR --> TV[Tavily]
    SR --> FC[Firecrawl]
    SR --> GC[Google CSE]
```

## Internal Module Dependencies

```
main.py
  └─ api/routes.py
       ├─ agents/research_agent.py
       │    ├─ agents/query_router.py
       │    ├─ agents/planner.py
       │    ├─ agents/discovery.py
       │    ├─ agents/reader.py
       │    ├─ agents/extraction.py
       │    ├─ agents/recovery.py
       │    ├─ agents/validation.py
       │    ├─ agents/conflict_resolution.py
       │    ├─ agents/competitive_analysis.py
       │    ├─ agents/procurement_analysis.py
       │    ├─ agents/decision.py
       │    ├─ agents/report_agent.py
       │    ├─ services/live_research.py
       │    ├─ services/knowledge_graph.py
       │    ├─ services/graph_service.py
       │    ├─ retrieval/hybrid_retrieval.py
       │    │    ├─ services/knowledge_graph.py
       │    │    └─ vector/vector_service.py
       │    └─ core/database.py
       ├─ services/portfolio_intelligence.py
       ├─ services/portfolio_docx.py
       ├─ services/oem_coverage.py
       └─ ingestion/pipeline_runner.py
```

## Related Documents

- [[knowledge/AI/TechStack|Tech Stack]]
- [[knowledge/AI/SystemOverview|System Overview]]
- [[knowledge/Architecture/BackendArchitecture|Backend Architecture]]

