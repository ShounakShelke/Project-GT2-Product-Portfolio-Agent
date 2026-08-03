# GT2 Refactoring — Implementation Plan

## Overview
Complete migration from fragmented 27+ agent architecture to **8 consolidated agents** with **Neo4j-first, retrieval-first, token-efficient** design.

---

## Phase 1: Foundation (Week 1)

### 1.1 Token Tracking Module
**Files to create:**
- `apps/backend/app/core/token_tracker.py` — Core tracking service
- `apps/backend/app/core/token_schema.py` — Pydantic models
- `apps/backend/app/core/token_budget.py` — Budget enforcement
- `docs/token.md` — Documentation

**Features:**
- Track input/output/total tokens per API call
- Per-model, per-agent, per-user, per-session statistics
- Daily/weekly/monthly aggregation
- Configurable budgets (warning/soft/hard limits)
- Auto-routing to cheaper models on soft limit
- Auto-refusal on hard limit (configurable)
- Dashboard-ready JSON export

### 1.2 Neo4j Schema Implementation
**Files to create:**
- `apps/backend/app/retrieval/cypher_templates.py` — Predefined Cypher queries
- `apps/backend/app/knowledge/schema.py` — Schema enforcement

**Schema (from prompt):**
- OEM, Product, Category, FuelType, Market, Region, Dealer
- Competitor, Specification, Application, CustomerSegment
- Document, Source, Technology, Regulation, Component
- Supplier, Feature
- Relationships: MANUFACTURES, BELONGS_TO, USES_FUEL, COMPETES_WITH, etc.
- Constraints: UNIQUE on key properties
- Indexes: name, city, category, etc.

### 1.3 Cypher Templates Library
**Common queries:**
- Entity lookup by name/id
- Neighbors (1-hop, 2-hop)
- Shortest path between entities
- Competitor products
- Products by category/fuel/market
- Dealer network by region
- Specifications aggregation
- Document search by product

### 1.4 Weekly Update Pipeline
**Files to create:**
- `apps/backend/app/tasks/weekly_update.py` — Scheduled task
- `apps/backend/app/services/sync_service.py` — Sync orchestration

**Features:**
- Scheduled weekly (cron: 0 2 * * 0)
- Incremental OEM data fetch
- Conflict detection & resolution
- Duplicate detection
- Schema validation
- Rollback on failure
- Audit logging
- JSON sync after Neo4j commit

---

## Phase 2: Agent Consolidation (Week 2)

### 2.1 Merge Discovery Agents
**Target:** `apps/backend/app/agents/discovery.py`
**Sources:**
- `apps/backend/app/agents/crawler_agent.py`
- `apps/backend/app/agents/oem_discovery_agent.py`
- `apps/backend/app/agents/research_agent.py`
- `apps/backend/Chatbot_v2/agents/research_agent.py`

**Features:**
- Parallel search (Tavily + Google + Bing)
- Freshness engine (30-day cache)
- Summarization before LLM
- Multi-source evidence collection
- Knowledge sync trigger

### 2.2 Merge Analysis Agents
**Target:** `apps/backend/app/agents/analysis.py`
**Sources:**
- `apps/backend/app/agents/competitive_analysis.py`
- `apps/backend/app/agents/procurement_analysis.py`
- `apps/backend/Chatbot_v2/agents/validation_agent.py`

**Features:**
- Competitive benchmarking
- Procurement optimization
- Deep reasoning queries
- Comparison analysis
- Recommendation engine

### 2.3 Merge Report Agents
**Target:** `apps/backend/app/agents/report.py`
**Sources:**
- `apps/backend/app/agents/report_agent.py`
- `apps/backend/app/agents/report.py`
- `apps/backend/Chatbot_v2/agents/formatter_agent.py`
- `apps/backend/Chatbot_v2/agents/portfolio_agent.py`

**Features:**
- Portfolio-Flash (concise, tables max 3)
- Portfolio-Max (detailed, tables max 10)
- DOCX export
- Markdown sanitization
- Table generation limits

### 2.4 Enhance Orchestrator
**Target:** `apps/backend/app/agents/orchestrator.py`
**Merge from:**
- `apps/backend/app/agents/query_router.py`
- `apps/backend/app/agents/planner.py`
- `apps/backend/app/agents/validation.py`
- `apps/backend/app/agents/product_validation.py`
- `apps/backend/app/agents/conflict_resolution.py`
- `apps/backend/Chatbot_v2/agents/query_planner.py`

**Features:**
- Intent detection
- Query decomposition
- Confidence gate (80%/95%)
- Token budget enforcement
- Progress tracking (frontend)
- Retry logic
- Fallback routing

### 2.5 Create Knowledge Graph Agent
**Target:** `apps/backend/app/agents/knowledge_graph.py`
**Sources:** New + parts of `kg_manager.py`

**Features:**
- Schema enforcement
- Weekly update orchestration
- Incremental upserts
- Conflict/duplicate detection
- JSON sync
- Rollback support

### 2.6 Create Monitoring Agent
**Target:** `apps/backend/app/agents/monitoring.py`
**Sources:** New

**Features:**
- Token tracking (all APIs)
- Cost calculation
- Latency metrics
- Alert thresholds
- Dashboard data export

### 2.7 Create Utility Agent
**Target:** `apps/backend/app/agents/utility.py`
**Sources:** New

**Features:**
- Progress tracking (WebSocket)
- Health checks
- Cache management
- Error handling
- Retry logic
- Logging

---

## Phase 3: Database Migration (Week 3)

### 3.1 Neo4j Migration
**Steps:**
1. Create Neo4j schema from `cypher_templates.py`
2. One-time JSON → Neo4j import
3. Validate data integrity
4. Switch primary reads to Neo4j
5. Keep JSON as backup (read fallback)
6. Enable bidirectional sync

### 3.2 Retrieval Order Enforcement
**Priority order:**
1. In-memory cache
2. Neo4j (via Python APIs)
3. JSON secondary store
4. Predefined Cypher templates
5. Validated LLM-generated Cypher
6. Web search
7. LLM reasoning (last resort)

### 3.3 JSON Sync Validation
- Automatic sync after every Neo4j write
- Versioned backups (daily)
- Conflict resolution: Neo4j wins
- Integrity checks

---

## Phase 4: Web Search Upgrade (Week 4)

### 4.1 Parallel Search Service
**Target:** `apps/backend/app/services/search_service.py`
**Features:**
- Tavily (primary)
- Google Custom Search (fallback 1)
- Bing Search (fallback 2)
- Concurrent execution
- Result deduplication
- Relevance ranking
- Summarization before LLM

### 4.2 Freshness Engine
- Cache results for 30 days
- Hash-based deduplication
- Source credibility scoring
- Auto-refresh on staleness

---

## Phase 5: Frontend Integration (Week 5)

### 5.1 Chatbar Toggle
- Portfolio-Flash / Portfolio-Max toggle
- Button group in chat input area
- Not in card expansion
- Persists per session

### 5.2 Progress Bar
- Real-time WebSocket updates
- Stages: Retrieving → Analyzing → Formatting → Exporting
- Token usage display
- Estimated time remaining

### 5.3 Token Dashboard (Admin)
- Daily/weekly/monthly charts
- Per-user, per-query, per-agent
- Cost projections
- Budget alerts

---

## Phase 6: Documentation (Ongoing)

### 6.1 Required Files
| File | Description |
|------|-------------|
| `architecture.md` | Complete redesign with diagrams |
| `agents.md` | 8 agents: purpose, I/O, deps, flow |
| `token.md` | Token tracking, budgets, metrics |
| `r27.md` | Deep research comparison |
| `neo4j.md` | Neo4j guide, schema, queries |
| `graphrag.md` | GraphRAG explanation |
| `retrieval.md` | Retrieval hierarchy |
| `knowledge_graph.md` | KG documentation |
| `implementation_plan.md` | This file |
| `migration_plan.md` | Step-by-step migration |
| `testing_plan.md` | Test strategy |

### 6.2 Diagram Requirements
- Mermaid diagrams for all docs
- Beginner-friendly analogy
- Detailed technical diagram
- Sequence diagrams for flows

---

## Migration Strategy

### Risk Mitigation
| Risk | Mitigation |
|------|------------|
| Neo4j migration fails | Keep JSON primary until validated 2 weeks |
| Agent merge breaks features | Feature flags, gradual rollout |
| Token tracking adds latency | Async logging, batch writes |
| Weekly updates conflict | Versioned nodes, conflict detection |

### Rollback Plan
1. **Immediate:** Feature flags disable new agents
2. **Short-term:** Revert to JSON primary, v1 agents
3. **Data:** Neo4j export → JSON, restore backups
4. **Frontend:** Toggle back to old UI

### Validation Gates
- [ ] Static analysis passes
- [ ] Unit tests: 100% coverage
- [ ] Integration tests: All passing
- [ ] Neo4j connectivity validated
- [ ] JSON sync validated
- [ ] Retrieval order validated
- [ ] Token accounting validated
- [ ] Fallback routing validated
- [ ] Documentation links valid
- [ ] Dead code removed
- [ ] Duplicate logic removed

---

## Success Metrics

| Metric | Current | Target |
|--------|---------|--------|
| Agent Count | 27+ | 8 |
| Token/Query | ~3,000-5,000 | <1,500 |
| Latency | Variable | <10s |
| Neo4j Confidence | Experimental | 95%+ |
| Weekly Updates | Manual | Automated |
| Doc Coverage | Partial | 100% |

---

## Timeline Summary

| Week | Focus | Deliverables |
|------|-------|--------------|
| 1 | Foundation | Token tracker, Neo4j schema, Cypher templates, Weekly pipeline |
| 2 | Agents | 8 consolidated agents, merged services |
| 3 | Database | Neo4j migration, retrieval order, JSON sync |
| 4 | Search | Parallel search, freshness engine |
| 5 | Frontend | Toggle, progress bar, token dashboard |
| 6+ | Polish | Documentation, testing, validation |

**Total: ~5-6 weeks**