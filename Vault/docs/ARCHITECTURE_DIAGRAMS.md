# ARCHITECTURE_DIAGRAMS.md

**Path:** `docs\ARCHITECTURE_DIAGRAMS.md`

# DRAF Architecture Diagrams

> **Date:** June 2026 | **Version:** Phase 10 (Dynamic Response Style Engine)
>
> This document contains two architecture diagrams for the DRAF (Deep Research Agent Flow) platform — one technical and one functional.

---

## Diagram 1 — Technical Architecture (Engineering Grade)

> Target audience: Software Engineers, Architects, Technical Reviewers

```mermaid
flowchart TD

    %% ── USER & FRONTEND ──────────────────────────────────────────────────
    subgraph FE["🖥️  Presentation Layer"]
        USER["👤 User"]
        REACT["React Frontend\nDrafWorkstation.tsx"]
        USER -->|"Question / Portfolio Request"| REACT
    end

    %% ── BACKEND API ──────────────────────────────────────────────────────
    subgraph API["⚙️  FastAPI Backend  (routes.py)"]
        GW["API Gateway / Request Handler"]
        EP_QUERY["POST /query/stream\nPOST /query"]
        EP_PORT["POST /portfolio/preview\nPOST /portfolio/docx"]
        EP_ADMIN["GET /admin/*\nIngestion • Review • Observability"]
        REACT -->|HTTP / SSE| GW
        GW --> EP_QUERY
        GW --> EP_PORT
        GW --> EP_ADMIN
    end

    %% ── QUERY PIPELINE ───────────────────────────────────────────────────
    subgraph QP["🧠  Query Intelligence Pipeline"]
        direction TB
        QR["Stage 0 · QueryRouter\nClassifies QueryType + intent facets"]
        PA["Stage 1 · PlannerAgent\nBuilds QueryPlan · required_sections\nrequired_fields · execution_stages"]
        RA["Stage 2–16 · ResearchAgent\nPipeline Orchestrator"]
        QR --> PA --> RA
    end

    %% ── DISCOVERY & READING ──────────────────────────────────────────────
    subgraph DR["🔍  Discovery & Reading  (Stages 2–4)"]
        DA["SourceDiscoveryService\n+ OEMDiscoveryAgent"]
        WR["WebReader\nHTML → RawDocument"]
        PR["PDFReader\nPyMuPDF → RawDocument"]
        LRS["LiveResearchService\nTavily · Firecrawl"]
        DA --> WR & PR
        DA -.->|"Live web search"| LRS
    end

    %% ── EXTRACTION & RECOVERY ────────────────────────────────────────────
    subgraph ER["🔬  Extraction & Recovery  (Stages 5–6)"]
        EX["Stage 5 · ExtractionAgent\nGVW · Payload · Price · Powertrain\nApplications → ExtractedProduct"]
        subgraph RO["MultiTierRecoveryPipeline  (Stage 6)"]
            AR["ApplicationRecoveryAgent\nProfile inference"]
            PLR["PayloadRecoveryAgent\nMath derivation (GVW - Kerb)"]
            GVWR["GVWRecoveryAgent\nGVW · GCW · GTW"]
            PRR["PriceRecoveryAgent\nEx-Showroom · Market Price"]
            TSM["TieredScraperMixin\nTavily/Firecrawl Live Search"]
            LLMB["Batched LLM Fallback (Tier 5)\nSingle Inference Request"]
        end
        EX --> RO
    end

    %% ── VALIDATION & CONFLICT ────────────────────────────────────────────
    subgraph VC["✅  Validation & Conflict Resolution  (Stages 7–8)"]
        FV["Stage 7 · FactValidator\nVerified / Partial / REJECT"]
        NC["NavigationDetectorAgent\nMenuCleanerAgent\nProductValidatorAgent"]
        CR["Stage 8 · ConflictResolutionAgent\nSource-weight scoring\nAuditable alternates retained"]
        FV --> NC --> CR
    end

    %% ── KNOWLEDGE LAYER ──────────────────────────────────────────────────
    subgraph KL["🗄️  Knowledge & Persistence Layer  (Stages 9–10)"]
        KGS["Stage 9 · KnowledgeGraphService\n─────────────────────\nNeo4j Knowledge KG (Primary)\nEntities, Relationships\nStructured product data\nMarket Intelligence"]
        VS["VectorService\nSemantic embeddings\nLocal FAISS store"]
        PRS["Stage 10 · ProductRegistryService\n─────────────────────\nSQLite Database (Cache)\nRaw Documents, HTML\nExtracted Text, Hashes\nCrawl History"]
        KGS --> VS
        KGS --> PRS
    end

    %% ── RETRIEVAL ─────────────────────────────────────────────────────────
    subgraph RET["🔎  Retrieval Assembly  (Stage 1)"]
        HRS["RetrievalService\n──────────────────────────────\n① Neo4j Knowledge Graph\n② Vector Search (FAISS)\n③ SQLite Knowledge Cache\nPriority: Neo4j > Vector > SQLite"]
    end

    %% ── INTELLIGENCE LAYER ────────────────────────────────────────────────
    subgraph IL["🧩  Intelligence & Analysis Agents  (Stages 11.5–14)"]
        RSA["Stage 11.5 · ResponseStyleAgent\n10 Dynamic Styles:\nFACT · PRODUCT · COMPARISON\nPROCUREMENT · FLEET_PLANNING\nOEM_STRATEGY · MARKET_RESEARCH\nPORTFOLIO · TECHNICAL_DEEP_DIVE\nGENERAL_QA"]
        CA["Stage 12 · CompetitiveAnalysisAgent\nKNOWN_COMPETITORS lookup\nSWOT · Market positioning\nAdvantages & Disadvantages"]
        PNA["Stage 13 · ProcurementAnalysisAgent\nOperational Fit Score\nCommercial Fit Score\nScalability Score · Risk Score"]
        DA2["Stage 14 · DecisionAgent\nDecisionSummary · TrustScore\nBlocker penalty (−15)\nBattery-only safety guard"]
        RSA --> CA --> PNA --> DA2
    end

    %% ── REPORT LAYER ──────────────────────────────────────────────────────
    subgraph RL["📋  Report & Answer Generation  (Stages 15–16)"]
        RGA["Stage 15 · ReportAgent\nAnalyst-style Markdown report"]
        LLM["Stage 16 · LLM Synthesis\nGemini / Groq\nDynamic consultant-persona prompt\nInjected: Products · Competitive\nProcurement · Decision · Context"]
        ANS["💬 Chatbot Answer\n(SSE streamed to UI)"]
        RGA --> LLM --> ANS
    end

    %% ── PORTFOLIO PIPELINE ────────────────────────────────────────────────
    subgraph PP["📁  Portfolio Generation Pipeline"]
        PIS["PortfolioIntelligenceService\nRegistry-first lookup\nGrouped by vehicle category\nUpcomingModelAgent\nTrust scoring"]
        IIS["ImageIntelligenceService\nGemini Vision validation"]
        DOCX["PortfolioDocxBuilder\nProfessional DOCX catalogue\n8-column format\nTier 1 & 2 sources only"]
        PORT_ANS["📄 Portfolio Report (DOCX)"]
        PIS --> IIS --> DOCX --> PORT_ANS
    end

    %% ── EXTERNAL DATA SOURCES ─────────────────────────────────────────────
    subgraph EXT["🌐  External Data Sources"]
        subgraph T1["Tier 1 — Official OEM  (Weight: 95–100)"]
            OEM1["OEM Websites\nTata · Ashok Leyland · Volvo\nScania · BharatBenz · Eicher\nMahindra · VECV + 26 more"]
            OEM2["OEM PDFs · Brochures\nSpec Sheets · Media Kits"]
        end
        subgraph T2["Tier 2 — Government  (Weight: 90)"]
            GOV["Vahan Dashboard\nMoRTH · ICAT · ARAI\n.gov.in portals"]
        end
        subgraph T3["Tier 3 — Commercial CV  (Weight: 73–80)"]
            COM["Truck Junction · TruckDekho\n91Trucks · TrucksBuses\nCardekho Trucks · CV India"]
        end
        subgraph T4["Tier 4 — Dealer  (Weight: 65)"]
            DLR["Authorized Dealers\nFleet Catalogues\nPrice Sheets"]
        end
    end

    %% ── EXTERNAL APIs ─────────────────────────────────────────────────────
    subgraph EAPI["🔌  External AI & Search APIs"]
        TAV["Tavily Search API\nWeb discovery"]
        FC["Firecrawl API\nWeb scraping"]
        GEM["Gemini API\nLLM synthesis + Vision"]
        GRQ["Groq API\nFast LLM inference"]
        GCSE["Google CSE\nImage search"]
    end

    %% ── BACKGROUND INGESTION ──────────────────────────────────────────────
    subgraph BG["⚙️  Background Ingestion Pipeline"]
        SCHED["Ingestion Scheduler\nDaily OEM cadence"]
        IFW["IngestionFramework\nPipeline runner"]
        SAR["SourceAdapterRegistry\nOEM · Govt · Commercial · Dealer"]
        SCHED --> IFW --> SAR
    end

    %% ── PIPELINE CONNECTIONS ──────────────────────────────────────────────
    EP_QUERY --> QP
    EP_PORT  --> PP
    QP       --> DR
    DR       --> ER
    ER       --> VC
    VC       --> KL
    KL       --> RET
    RET      --> IL
    IL       --> RL

    %% external data → ingestion → registry
    EXT  -->|"HTTP · PDF · Structured"| BG
    EAPI -->|"Search & scrape results"| DR
    BG   -->|"Validated products"| PRS

    %% retrieval reads from all three stores
    PRS  --> HRS
    KGS  --> HRS
    VS   --> HRS

    %% portfolio reads from registry
    PRS  --> PIS

    %% LLM APIs
    LRS  -->|"Tavily / Firecrawl"| TAV & FC
    LLM  -->|"Gemini / Groq"| GEM & GRQ
    IIS  -->|"Vision"| GEM
    DA   -->|"Image search"| GCSE

    %% style
    style FE   fill:#1a1a2e,color:#e0e0ff,stroke:#4a4a8a
    style API  fill:#16213e,color:#e0e0ff,stroke:#4a4a8a
    style QP   fill:#0f3460,color:#e0e0ff,stroke:#5a7fc4
    style DR   fill:#0f3460,color:#e0e0ff,stroke:#5a7fc4
    style ER   fill:#0f3460,color:#e0e0ff,stroke:#5a7fc4
    style VC   fill:#0f3460,color:#e0e0ff,stroke:#5a7fc4
    style KL   fill:#1a3a5c,color:#e0e0ff,stroke:#2a7fcf
    style RET  fill:#1a3a5c,color:#e0e0ff,stroke:#2a7fcf
    style IL   fill:#0d2137,color:#e0e0ff,stroke:#1a6fb5
    style RL   fill:#0d2137,color:#e0e0ff,stroke:#1a6fb5
    style PP   fill:#1e2a45,color:#e0e0ff,stroke:#3a6ea8
    style EXT  fill:#1a2e1a,color:#e0f0e0,stroke:#3a8a3a
    style T1   fill:#1a3a1a,color:#e0f0e0,stroke:#4a9a4a
    style T2   fill:#1a3a1a,color:#e0f0e0,stroke:#4a9a4a
    style T3   fill:#1a3a1a,color:#e0f0e0,stroke:#4a9a4a
    style T4   fill:#1a3a1a,color:#e0f0e0,stroke:#4a9a4a
    style EAPI fill:#2e1a2e,color:#f0e0f0,stroke:#8a3a8a
    style BG   fill:#2e2a1a,color:#f0f0e0,stroke:#8a7a3a
    style RO   fill:#0a2540,color:#e0e0ff,stroke:#1a5f9a
```

---

## Diagram 2 — Functional Architecture (Business Overview)

> Target audience: Managers, Business Stakeholders, Recruiters, Non-Technical Reviewers

```mermaid
flowchart TD

    USER["👤 User\n(Fleet Manager · Procurement Officer\nProduct Strategist · Analyst)"]

    Q["💬 Ask a Question  or  Request a Portfolio\n─────────────────────────────────────\n'Compare Volvo FM vs Scania 45R'\n'Which truck for 500 km long-haul?'\n'Generate Tata Motors portfolio'"]

    INT["🧠 DRAF Understands Intent\n─────────────────────────────────────\nIdentifies: Product · Comparison · Procurement\nFleet · OEM Strategy · Market Research"]

    SRC["🔍 Searches Trusted Sources\n─────────────────────────────────────\nOEM Websites & Brochures\nGovernment Portals (Vahan, ARAI)\nIndustry Databases\nCommercial Vehicle Platforms"]

    COL["📥 Collects & Reads Information\n─────────────────────────────────────\nWebpages · PDF Brochures\nSpec Sheets · Price Lists"]

    VAL["✅ Validates & Cross-Checks Data\n─────────────────────────────────────\nSource confidence scoring (Tier 1–5)\nConflict resolution\nMenu / navigation pollution removal"]

    REC["🔧 Recovers Missing Details\n─────────────────────────────────────\nMathematically derives Payload & GVW\nInfers application profiles\nFills missing price references"]

    INT2["📊 Builds Product Intelligence\n─────────────────────────────────────\nProduct Registry · Knowledge Graph\nVector Search Database\nFull attribute profiles per vehicle"]

    COMP["⚔️ Compares Alternatives\n─────────────────────────────────────\nHead-to-head benchmarking\nMarket positioning\nStrengths & weaknesses (SWOT)"]

    PROC["💼 Analyzes Procurement & Business Fit\n─────────────────────────────────────\nOperational Fit Score\nCommercial Fit Score\nScalability & Risk Score\nDecision Score · Trust Score"]

    GEN["🤖 Generates Final Insights\n─────────────────────────────────────\nDynamic format selected by intent\nConsultant-grade LLM synthesis\nFact-grounded · source-cited"]

    CHAT["💬 Interactive Chat Answer\n─────────────────────────────────────\nFact answers · Product overviews\nComparisons · Procurement advice\nFleet recommendations\nOEM strategy analysis"]

    PORT["📄 Portfolio Report (DOCX)\n─────────────────────────────────────\nGrouped by vehicle category\nSpecs · Images · Sources\nProfessional catalogue format"]

    %% main flow
    USER --> Q --> INT --> SRC --> COL --> VAL --> REC --> INT2 --> COMP --> PROC --> GEN
    GEN -->|"Chatbot query"| CHAT
    GEN -->|"Portfolio request"| PORT

    %% side panel: sources
    subgraph SRCS["🌐 Trusted Information Sources"]
        S1["🏭 Tier 1 · OEM Websites & PDFs\nTata · Volvo · Scania · Ashok Leyland\nBharatBenz · Eicher · Mahindra + 27 more"]
        S2["🏛️ Tier 2 · Government Portals\nVahan · MoRTH · ICAT · ARAI"]
        S3["📰 Tier 3 · Industry Platforms\nTruck Junction · TruckDekho\n91Trucks · TrucksBuses · CV India"]
        S4["🏪 Tier 4 · Dealer & Fleet Sources\nAuthorized dealers · Fleet catalogues"]
    end

    %% side panel: engine
    subgraph ENGINE["⚙️ Core Intelligence Engine"]
        E1["🔍 Product Discovery\nSource-tier aware crawling"]
        E2["🤖 AI Research Agents\nGemini · Groq · Tavily · Firecrawl"]
        E3["✅ Data Validation\nFact scoring · Conflict resolution"]
        E4["🕸️ Knowledge Graph\n9 node types · 8 relationship types"]
        E5["🗄️ Product Registry\nSQLite persistent intelligence store"]
        E6["⚔️ Competitive Benchmarking\nSWOT · Market positioning"]
        E7["💼 Recommendation Engine\nDecision + Trust scoring"]
        E8["🎨 Response Style Engine\n10 dynamic answer formats"]
    end

    %% side panel: outputs
    subgraph OUTS["📦 What DRAF Delivers"]
        O1["📌 Technical Specifications\nGVW · Payload · Powertrain · Range"]
        O2["💡 Procurement Advice\nRisk-scored vendor shortlisting"]
        O3["📊 Product Comparisons\nSide-by-side with verdict"]
        O4["🚛 Fleet Recommendations\nUse-case matched vehicles"]
        O5["📄 DOCX Portfolio Reports\nReady for presentations"]
    end

    %% link side panels
    SRCS -.->|"feeds"| SRC
    ENGINE -.->|"powers"| INT2
    GEN -.->|"produces"| OUTS

    %% styling
    style USER  fill:#1a1a2e,color:#ffffff,stroke:#4a4aff
    style Q     fill:#16213e,color:#ffffff,stroke:#4a4aff
    style INT   fill:#0f3460,color:#ffffff,stroke:#5a7fc4
    style SRC   fill:#0f3460,color:#ffffff,stroke:#5a7fc4
    style COL   fill:#0f3460,color:#ffffff,stroke:#5a7fc4
    style VAL   fill:#0f3460,color:#ffffff,stroke:#5a7fc4
    style REC   fill:#0f3460,color:#ffffff,stroke:#5a7fc4
    style INT2  fill:#1a3a5c,color:#ffffff,stroke:#2a7fcf
    style COMP  fill:#1a3a5c,color:#ffffff,stroke:#2a7fcf
    style PROC  fill:#1a3a5c,color:#ffffff,stroke:#2a7fcf
    style GEN   fill:#0d2137,color:#ffffff,stroke:#1a6fb5
    style CHAT  fill:#1b4332,color:#ffffff,stroke:#40916c
    style PORT  fill:#1b4332,color:#ffffff,stroke:#40916c
    style SRCS  fill:#1a3a1a,color:#e0f0e0,stroke:#3a8a3a
    style ENGINE fill:#2e2a1a,color:#f0f0e0,stroke:#8a7a3a
    style OUTS  fill:#2e1a2e,color:#f0e0f0,stroke:#8a3a8a
```

---

## Summary: Key Architecture Decisions

| Decision | Detail |
|---|---|
| **Pipeline stages** | 16 sequential stages + Stage 11.5 (dynamic response style) |
| **Single source of truth** | Product Registry (SQLite) shared by chatbot & portfolio paths |
| **Source tiers** | Tier 1–5 with defined confidence weights (95–65) |
| **Retrieval strategy** | Structured registry → Knowledge Graph → Vector (priority order) |
| **LLM providers** | Gemini (primary) + Groq (fallback), both consultant-persona prompted |
| **Response flexibility** | 10 dynamic answer styles based on query intent |
| **Knowledge graph** | 9 node types, 8 canonical relationship edges |
| **Recovery engines** | Application · Payload · GVW/GCW/GTW · Price |
| **Scoring model** | Operational Fit · Commercial Fit · Scalability · Risk · Decision · Trust |

## Phase 1 GraphRAG Addendum

```mermaid
flowchart LR
    U["User Query"] --> EE["EntityExtractor"]
    EE --> GQE["GraphQueryEngine"]
    GQE --> N4J[("Neo4j Product Portfolio Graph")]
    N4J --> GR["GraphRetriever"]
    VS[("FAISS / Vector Service")] --> CB["ContextBuilder"]
    GR --> CB
    CB --> LLM["LLM Response Generation"]
    CB --> PI["PortfolioAnalysisEngine"]
    CB --> CI["ComparativeIntelligenceEngine"]
    PI --> REC["Actionable Strategy Recommendation"]
    CI --> REC
    LLM --> REC
```

```mermaid
flowchart TD
    JSON["JSON / company_info / Tata Motors"] --> ING["GraphIngestionService"]
    CSV["CSV"] --> ING
    API["API Feed"] --> ING
    UP["Manual Upload"] --> ING
    ING --> MERGE["Idempotent MERGE Upsert"]
    MERGE --> KG[("Neo4j")]
    SYNC["GraphSyncService"] --> CHG["Change Detection"]
    CHG --> ING
    SCHED["GraphScheduler"] --> SYNC
    SCHED --> REL["RelationshipUpdater"]
    REL --> KG
```
