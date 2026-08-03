# Project Index — Profolio v0.3.0

> **Architecture:** Minimal 8-Agent Cognition · Phase 2 Migration Complete

---

## System Overview

```mermaid
graph TB
    USER([User Query]) --> ORCH

    subgraph "Execution Pipeline"
        ORCH[OrchestratorAgent<br/>Intent · Decompose · Route]
        ORCH --> RET[(RetrievalEngine<br/>Neo4j / JSON / Cache)]
        RET -->|≥95% Confidence| RPT
        RET -->|<80% Confidence| DISC
        DISC[DiscoveryAgent<br/>Parallel Search · Freshness Check] --> KGS
        KGS[KnowledgeGraphAgent<br/>MERGE Upserts · JSON Sync] --> RET
        RET --> ANL
        ANL[AnalysisAgent<br/>Benchmarking · Procurement · Reasoning] --> RPT
        RPT[ReportAgent<br/>Flash / Max · DOCX Export]
    end

    subgraph "Infrastructure Layer"
        MON[MonitoringAgent<br/>Token Costs · Alerts · Dashboard]
        UTL[UtilityAgent<br/>Health · WebSocket · Errors]
        TKT[TokenTracker<br/>Budget · Auto-routing]
    end

    RPT --> USER
    ORCH -.-> MON
    ORCH -.-> UTL
    ORCH -.-> TKT
```

---

## Agent Dependency Map

```mermaid
graph TD
    orchestrator_py --> app_schemas_research
    orchestrator_py --> app_schemas_enums
    orchestrator_py --> app_services_oem_registry
    orchestrator_py --> app_agents_discovery
    orchestrator_py --> app_agents_analysis
    orchestrator_py --> app_agents_report
    orchestrator_py --> app_agents_knowledge_graph
    orchestrator_py --> app_agents_monitoring
    orchestrator_py --> app_agents_utility
    orchestrator_py --> app_core_token_tracker
    orchestrator_py --> app_core_config

    discovery_py --> app_schemas_research
    discovery_py --> app_schemas_enums
    discovery_py --> app_services_catalog
    discovery_py --> app_services_oem_registry
    discovery_py --> app_services_registry_evidence
    discovery_py --> app_services_parallel_search
    discovery_py --> crawlee_crawlers

    analysis_py --> __future__
    analysis_py --> app_schemas_research
    analysis_py --> app_core_config
    analysis_py --> app_core_token_tracker

    report_py --> app_schemas_research
    report_py --> app_services_portfolio_intelligence
    report_py --> app_core_config
    report_py --> app_core_token_tracker

    knowledge_graph_py --> app_core_graph_service
    knowledge_graph_py --> app_schemas_research
    knowledge_graph_py --> app_services_catalog

    monitoring_py --> app_core_token_tracker
    monitoring_py --> app_core_config

    utility_py --> app_core_config
    utility_py --> fastapi_websockets

    token_tracker_py --> app_core_database
    token_tracker_py --> sqlalchemy_ext_asyncio

    routes_py --> app_agents_orchestrator
    routes_py --> app_schemas_research
    routes_py --> app_core_database
    routes_py --> fastapi
```

---

## Frontend Dependency Map

```mermaid
graph TD
    routes_index_tsx --> useWorkspace
    routes_index_tsx --> components_chat_Hero
    routes_index_tsx --> components_chat_ChatInput
    routes_index_tsx --> components_MarkdownRenderer
    routes_index_tsx --> lib_product_portfolio_api

    useWorkspace --> lib_workspace_context_tsx
    lib_workspace_context_tsx --> lib_product_portfolio_api
    lib_workspace_context_tsx --> lib_response_formatter
    lib_workspace_context_tsx --> lib_chat_store

    lib_product_portfolio_api --> streamResearchQuery
    lib_product_portfolio_api --> generatePortfolioDocx
    lib_product_portfolio_api --> downloadText

    components_chat_Hero --> framer_motion
    components_chat_Hero --> lucide_react
    components_chat_ChatInput --> framer_motion
    components_chat_ChatInput --> lucide_react

    components_MarkdownRenderer --> react_markdown
    components_MarkdownRenderer --> rehype_highlight
    components_MarkdownRenderer --> remark_gfm
```

---

## Backend Module Map

```mermaid
graph LR
    subgraph "app/agents/ — 8 Consolidated Agents"
        ORC[orchestrator.py]
        DSC[discovery.py]
        ANL[analysis.py]
        RPT[report.py]
        KGP[knowledge_graph.py]
        MON[monitoring.py]
        UTL[utility.py]
    end

    subgraph "app/core/"
        CFG[config.py]
        DB[database.py]
        TKT[token_tracker.py]
        CHM[chatbot_manager.py]
    end

    subgraph "app/services/"
        CAT[catalog.py]
        OEM[oem_registry.py]
        SRC[parallel_search.py]
        VEC[vector_service.py]
        GRP[graph_service.py]
        PRT[portfolio_intelligence.py]
        FRS[freshness_engine.py]
    end

    subgraph "app/schemas/"
        RSC[research.py — AgentReport]
        ENM[enums.py — QueryIntent]
    end

    subgraph "app/api/"
        RTS[routes.py]
    end

    RTS --> ORC
    ORC --> DSC & ANL & RPT & KGP & MON & UTL
    ORC --> CFG & TKT
    DSC --> CAT & OEM & SRC & FRS
    ANL --> CFG & TKT
    RPT --> PRT & CFG & TKT
    KGP --> GRP & CAT
    MON --> TKT
    UTL --> CFG
    TKT --> DB
    ORC & DSC & ANL & RPT --> RSC & ENM
```

---

## Key File Locations

| File | Purpose |
|------|---------|
| `apps/backend/app/agents/orchestrator.py` | Entry point for all queries — intent, confidence gates, routing |
| `apps/backend/app/agents/discovery.py` | Parallel web search + freshness check |
| `apps/backend/app/agents/analysis.py` | Benchmarking, procurement, multi-hop reasoning |
| `apps/backend/app/agents/report.py` | Flash/Max output formatting, DOCX generation |
| `apps/backend/app/agents/knowledge_graph.py` | Neo4j schema enforcement + MERGE upserts |
| `apps/backend/app/agents/monitoring.py` | Token cost tracking, dashboard export |
| `apps/backend/app/agents/utility.py` | WebSocket progress, health checks, error handling |
| `apps/backend/app/core/token_tracker.py` | Budget enforcement, auto model switching |
| `apps/backend/app/api/routes.py` | FastAPI routes → OrchestratorAgent |
| `apps/backend/app/schemas/research.py` | AgentReport schema (all fields have defaults) |
| `apps/frontend/src/routes/index.tsx` | Main chat page — unified, no model toggles |
| `apps/frontend/src/lib/workspace-context.tsx` | Simplified state management |
| `apps/frontend/src/components/chat/ChatInput.tsx` | Input component (model selector removed) |
| `archive/Chatbot_v2/` | Archived legacy V2 chatbot code |

---

## Confidence Routing Logic

```mermaid
flowchart TD
    Q[User Query] --> ORCH[OrchestratorAgent]
    ORCH --> RET[RetrievalEngine<br/>Neo4j + JSON + Cache]
    RET --> CONF{Confidence Score}

    CONF -->|≥ 95%| FAST[Fast Path<br/>Skip Discovery entirely]
    CONF -->|80–94%| PART[Partial Confidence<br/>Proceed with Analysis]
    CONF -->|< 80%| SLOW[Trigger DiscoveryAgent<br/>Parallel web search]

    FAST --> RPT[ReportAgent]
    PART --> ANL[AnalysisAgent] --> RPT
    SLOW --> KGP[KnowledgeGraphAgent<br/>Upsert new data] --> ANL --> RPT
    RPT --> STREAM[NDJSON Stream → Frontend]
```

---

*Auto-generated project index for Profolio v0.3.0*  
*Last updated: 2026-07-29 — Minimal 8-Agent Architecture*
