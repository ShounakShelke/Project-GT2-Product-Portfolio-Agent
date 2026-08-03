# ARCHITECTURE.md

**Path:** `docs\ARCHITECTURE.md`

# Profolio — Architecture Reference

> **Project:** Deep Research Product Portfolio Agent  
> **Version:** 0.2.0  
> **Last Updated:** 2026-07-20

---

## 1. High-Level Architecture

```mermaid
graph TB
    subgraph FE["Frontend — React/Vite (Port 5173)"]
        UI[Hero Page\nSuggested Prompts]
        CHAT[Chat Interface\nStreaming UI]
        PORT[Portfolio Page\nDOCX Generator]
        KG[Knowledge Graph\nCypher Explorer]
        SET[Settings Page]
        TC[Test Center]
    end

    subgraph BE["Backend — FastAPI (Port 8000)"]
        API[API Layer\nroutes.py · 27 endpoints]
        PIPE[16-Stage Research Pipeline\nResearchAgent]
        SCHED[Ingestion Scheduler]
    end

    subgraph DATA["Data Layer"]
        SQL[(SQLite\ndraf_local.db\n~21MB)]
        NEO[Neo4j\nKnowledge Graph]
        VEC[Vector Store\nsentence-transformers]
    end

    subgraph LLM["LLM Layer"]
        GEM[Gemini 2.0 Flash\nPrimary]
        GRQ[Groq LLaMA 3.3-70b\nFallback]
    end

    subgraph SEARCH["Search Layer"]
        TAV[Tavily\nPrimary]
        FIR[Firecrawl\nSecondary]
        GSE[Google CSE\nTertiary]
    end

    FE -->|NDJSON Stream\nREST| API
    API --> PIPE
    PIPE --> DATA
    PIPE --> LLM
    PIPE --> SEARCH
    SCHED -->|Continuous| PIPE
```

---

## 2. Frontend Architecture

### Component Tree

```
Root Layout (__root.tsx)
├── SidebarProvider
│   ├── AppSidebar (navigation)
│   │   ├── Logo + "Profolio" branding
│   │   ├── Nav links: /, /portfolio, /knowledge-graph, /settings, /about, /test-center
│   │   └── System status indicators
│   └── Main Content Area
│       ├── Header (sticky, SidebarTrigger + breadcrumb)
│       └── Outlet (active route)
│           ├── index.tsx (/)
│           │   ├── Hero (when no chat)
│           │   │   ├── Logo + Title
│           │   │   ├── Use-case chips
│           │   │   ├── ModelSelector
│           │   │   └── Suggested Prompts (6 cards)
│           │   └── ConversationView (when chat active)
│           │       ├── Message[] (user + assistant)
│           │       ├── ThinkingIndicator
│           │       └── ChatInput (fixed bottom)
│           ├── portfolio.tsx (/portfolio)
│           ├── knowledge-graph.tsx (/knowledge-graph)
│           ├── settings.tsx (/settings)
│           ├── about.tsx (/about)
│           └── test-center.tsx (/test-center)
```

### State Management (WorkspaceContext)

```typescript
interface WorkspaceContext {
  messages: Message[]           // conversation history
  sendMessage(text, opts)       // streams a new message
  regenerateLast()              // re-runs last query
  clearChat()                   // wipes messages
  isStreaming: boolean          // streaming lock
  chatbotVersion: "Portfolio_V1" | "Portfolio_V2"
  setChatbotVersion(v)
  maxThinking: boolean          // extended reasoning mode
  setMaxThinking(b)
}
```

### Routing (TanStack Router)

| Route | Component | Purpose |
|-------|-----------|---------|
| `/` | `index.tsx` | Chat interface — hero + conversation |
| `/portfolio` | `portfolio.tsx` | DOCX portfolio generator |
| `/knowledge-graph` | `knowledge-graph.tsx` | Cypher query + graph visualization |
| `/settings` | `settings.tsx` | API keys, providers, configuration |
| `/about` | `about.tsx` | Architecture overview |
| `/test-center` | `test-center.tsx` | Automated testing UI |

---

## 3. Backend Architecture

### FastAPI Application

```mermaid
graph TD
    START[uvicorn start] --> LIFE[lifespan context\ninit_db + migrations]
    LIFE --> APP[FastAPI app instance]
    APP --> CORS[CORSMiddleware\nallow localhost:5173]
    APP --> ROUTER[APIRouter → routes.py]
    ROUTER --> DEPS[Dependency Injection\nget_session → AsyncSession]
```

### 16-Stage Research Pipeline

```mermaid
flowchart TD
    Q[Query Input] --> S0[Stage 0\nQuery Classification\nQueryRouter]
    S0 --> S1[Stage 1\nNeo4j KG Search\nCypher lookup]
    S1 -->|Cache Hit| S16
    S1 -->|Cache Miss| S2
    S2[Stage 2\nResearch Planning\nPlannerAgent] --> S3
    S3[Stage 3\nSource Discovery\nSourceDiscoveryService] --> S4
    S4[Stage 4\nWeb Reading\nWebReader] --> S5
    S5[Stage 5\nPDF Reading\nPDFReader] --> S6
    S6[Stage 6\nFact Extraction\nExtractionAgent] --> S7
    S7[Stage 7\nField Recovery\nRecoveryOrchestrator] --> S8
    S8[Stage 8\nValidation\nFactValidator] --> S9
    S9[Stage 9\nConflict Resolution\nConflictResolutionAgent] --> S10
    S10[Stage 10\nRegistry Persistence\nProductRegistryService] --> S11
    S11[Stage 11\nKG Update\nKnowledgeGraphService] --> S12
    S12[Stage 12\nRetrieval Assembly\nHybridRetrievalService] --> S13
    S13[Stage 13\nCompetitive Analysis\nCompetitiveAnalysisAgent] --> S14
    S14[Stage 14\nProcurement Analysis\nProcurementAnalysisAgent] --> S15
    S15[Stage 15\nDecision Synthesis\nDecisionAgent] --> S16
    S16[Stage 16\nReport Generation\nReportAgent + LiveResearch]
    S16 --> OUT[AgentReport JSON\n+ Streaming Events]
```

---

## 4. Knowledge Graph Architecture

### Neo4j Node Schema

| Label | Key Properties |
|-------|---------------|
| `OEM` | `name`, `country`, `founded`, `hq` |
| `Product` | `name`, `manufacturer`, `category`, `powertrain`, `gvw`, `payload`, `price`, `range`, `power`, `torque` |
| `Category` | `name`, `code`, `parent` |
| `Application` | `name`, `industry` |
| `Feature` | `name`, `type` |

### Neo4j Relationship Schema

```mermaid
graph LR
    OEM -->|MAKES| Product
    OEM -->|COMPETES_WITH| OEM
    Product -->|BELONGS_TO| Category
    Product -->|USED_FOR| Application
    Product -->|HAS_FEATURE| Feature
    Product -->|COMPETES_WITH| Product
    Category -->|PARENT_OF| Category
```

### Two-Database Strategy

```
SQLite (draf_local.db)          Neo4j (Knowledge Graph)
─────────────────────           ──────────────────────
Raw crawl data                  Canonical entities
HTML/text cache                 Relationships
Content hashes                  Graph traversal
Change history                  Cypher queries
Ingestion jobs                  Fast neighborhood lookup
Review queue                    Schema-aware search
Vector embeddings               ← synced via GraphSyncService
```

---

## 5. LLM Routing Architecture

```mermaid
graph TD
    REQ[LLM Request] --> ROUTER{LLM Router}
    ROUTER -->|primary| GEM[Gemini 2.0 Flash]
    ROUTER -->|fallback on error| GRQ[Groq LLaMA 3.3-70b]
    GEM -->|MaxThinking=true| THINK[Extended\nReasoning Budget]
    GEM -->|MaxThinking=false| FAST[Standard\nGeneration]
    GEM -->|timeout/error| GRQ
    GRQ --> OUT[Response]
    THINK --> OUT
    FAST --> OUT
```

**Provider selection logic:**
- `LLM_PRIMARY_PROVIDER=gemini` → uses `GEMINI_API_KEY` + `GEMINI_MODEL`
- `LLM_FALLBACK_PROVIDER=groq` → uses `GROQ_API_KEY` + `GROQ_MODEL`
- Fallback triggers on: timeout, rate limit, API error, missing key

---

## 6. GraphRAG Hybrid Retrieval

```mermaid
sequenceDiagram
    participant Q as Query
    participant HR as HybridRetrievalService
    participant VS as VectorService
    participant GS as GraphService
    participant KR as KnowledgeRepository

    Q->>HR: retrieve(query, products, limit=20)
    HR->>KR: structured lookup (SQL)
    HR->>VS: vector search (embeddings)
    HR->>GS: Cypher neighborhood query
    HR->>HR: fuse results (deduplicate + score)
    HR-->>Q: ranked RetrievalHit[]
```

**Fusion Strategy:**
1. Structured SQL hits (highest confidence — exact product matches)
2. Graph neighborhood hits (relationship-aware)
3. Vector similarity hits (semantic)
4. Deduplication by source URL
5. Final ranking by combined score

---

## 7. Portfolio Generation Flow

```mermaid
flowchart LR
    REQ[POST /portfolio/docx\nor /portfolio/preview] --> PIS
    PIS[PortfolioIntelligenceService] --> CANON{Canonical\nData?}
    CANON -->|Yes| JSON[Load local JSON\ninstant result]
    CANON -->|No| PIPE[Run pipeline\nfor OEM]
    JSON --> REPORT[PortfolioReport]
    PIPE --> REPORT
    REPORT --> DOCX[PortfolioDocxBuilder\npython-docx]
    DOCX --> FILE[.docx file download]
```

**Portfolio columns:** Image, Name, Category, Application, Fuel, Price, Payload, GVW, Power, Torque, Mileage, Passengers, Range, Warranty, Competitor

---

## 8. Streaming Event Protocol

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant BE as Backend
    participant PIPE as Pipeline

    FE->>BE: POST /query/stream (QueryRequest)
    BE->>PIPE: agent.stream(request)
    loop Each stage
        PIPE-->>BE: {type:"log", payload:{ts, msg, kind}}
        BE-->>FE: NDJSON line
        PIPE-->>BE: {type:"step", payload:{activeStep:N}}
        BE-->>FE: NDJSON line
    end
    PIPE-->>BE: {type:"report", payload:AgentReport}
    BE-->>FE: NDJSON line (final)
```

**Event Types:**
| Type | Payload | Purpose |
|------|---------|---------|
| `log` | `{ts, msg, kind}` | Pipeline progress log |
| `step` | `{activeStep: N}` | Active stage indicator (0-16) |
| `report` | `AgentReport` | Final research report |
| `error` | `{message}` | Pipeline error |

---

## 9. Deployment Architecture

```mermaid
graph TB
    subgraph LOCAL["Local Development"]
        RB[run.bat] --> BK[Backend :8000]
        RB --> FE[Frontend :5173]
    end

    subgraph DOCKER["Docker (Production)"]
        DC[docker compose up] --> BKC[backend container :8000]
        DC --> FEC[frontend container :80]
        BKC --> VOL[(SQLite volume)]
    end

    subgraph CI["CI/CD — GitHub Actions"]
        PUSH[git push] --> TEST[pytest + npm build]
        TEST -->|pass| BUILD[Docker build]
        BUILD --> DEPLOY[Deploy]
    end
```