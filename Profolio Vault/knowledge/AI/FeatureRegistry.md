# FeatureRegistry.md

**Path:** `knowledge\AI\FeatureRegistry.md`

---
title: "Feature Registry"
created: 2026-07-20
tags: [features, capabilities]
related: [SystemOverview, ImportantFiles]
---

# ✨ Feature Registry

## Core Features

| Feature | Status | Priority | Documentation |
|---------|--------|----------|---------------|
| 16-Stage Agentic Pipeline | ✅ Active | P0 | [[knowledge/Features/AgenticPipeline]] |
| Neo4j Knowledge Graph | ✅ Active | P0 | [[knowledge/Features/KnowledgeGraph]] |
| GraphRAG Hybrid Retrieval | ✅ Active | P0 | [[knowledge/Features/GraphRAG]] |
| DOCX Portfolio Generator | ✅ Active | P0 | [[knowledge/Features/PortfolioGenerator]] |
| Multi-LLM Routing | ✅ Active | P0 | [[knowledge/Features/MultiLLMRouting]] |
| Multi-Source Search | ✅ Active | P0 | [[knowledge/Features/MultiSourceSearch]] |
| Continuous Ingestion | ✅ Active | P1 | [[knowledge/Features/IngestionPipeline]] |
| Real-time Streaming | ✅ Active | P0 | [[knowledge/Features/StreamingResponses]] |
| Chatbot V2 | ✅ Active | P1 | [[knowledge/Features/ChatbotV2]] |
| Testing Suite | ✅ Active | P1 | [[knowledge/Features/TestingSuite]] |

## Feature Details

### 16-Stage Agentic Pipeline
- Query Classification → Research Planning → Source Discovery → Web/Document Reading → PDF/Brochure Reading → Fact Extraction → Field Recovery → Validation → Conflict Resolution → Registry Persistence → KG Update → Retrieval Assembly → Competitive Analysis → Procurement Analysis → Decision Synthesis → Report Generation → Final Answer

### Neo4j Knowledge Graph
- Node types: OEM, Vehicle, Variant, Category, Application, Industry, Powertrain, Competitor, Source
- Relationships: MAKES, BELONGS_TO, COMPETES_WITH, USED_FOR, SERVES, POWERED_BY, HAS_SOURCE
- TTL-based query caching
- Automatic retry with exponential backoff

### GraphRAG Hybrid Retrieval
- Layer 1: Exact model match (score=1.0)
- Layer 2: Structured registry facts (score 0.80-0.98)
- Layer 3: Graph context (score 0.82-0.88)
- Layer 4: Vector semantic search (capped at 0.72)

### Multi-LLM Routing
- Primary: Gemini 2.0 Flash
- Fallback: Groq LLaMA 3.3-70b
- MaxThinking mode for extended reasoning budget
- Configurable temperature/tokens per mode

### Multi-Source Search
- Primary: Tavily API
- Secondary: Firecrawl API
- Tertiary: Google Custom Search
- 5-tier evidence hierarchy

## Related Documents

- [[knowledge/AI/SystemOverview|System Overview]]
- [[knowledge/Architecture/SystemArchitecture|System Architecture]]
- [[knowledge/INDEX|Full Index]]

