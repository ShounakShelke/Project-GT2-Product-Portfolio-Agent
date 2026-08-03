# GT2 Refactoring — Migration Plan

## Migration Philosophy
**"Retrieval-First, LLM-Last" — Migrate incrementally with zero-downtime guarantees**

---

## Phase 1: Foundation Setup (Pre-Migration)

### 1.1 Environment Preparation
- [ ] Provision Neo4j Aura/Enterprise instance
- [ ] Configure connection pooling (max 50 connections)
- [ ] Set up indexes and constraints per schema
- [ ] Create read replicas for query distribution
- [ ] Configure backup schedule (daily incremental, weekly full)

### 1.2 Token Tracking Baseline
- [ ] Deploy `token_tracker.py` alongside existing code
- [ ] Instrument all LLM calls (Gemini, Groq)
- [ ] Instrument web search calls (Tavily)
- [ ] Instrument embedding calls
- [ ] Run 1 week to establish baseline metrics
- [ ] Set initial budgets at 150% of baseline

### 1.3 Cypher Templates Validation
- [ ] Write all predefined Cypher queries
- [ ] Benchmark each query (<50ms target)
- [ ] Add parameter validation
- [ ] Cache query plans
- [ ] Document in `cypher_templates.py`

---

## Phase 2: Agent Consolidation (Parallel Development)

### 2.1 Branch Strategy
```
main
├── feature/agent-consolidation (merge target)
├── feature/neo4j-migration
├── feature/web-search-upgrade
└── feature/frontend-integration
```

### 2.2 Agent-by-Agent Migration

#### 2.2.1 Discovery Agent
**Files:**
- NEW: `apps/backend/app/agents/discovery.py`
- DEPRECATE: `crawler_agent.py`, `oem_discovery_agent.py`, `research_agent.py` (v1)
- DEPRECATE: `Chatbot_v2/agents/research_agent.py` (v2)

**Migration Steps:**
1. Create new `DiscoveryAgent` class with consolidated logic
2. Add feature flag: `USE_NEW_DISCOVERY=true`
3. Run parallel: old + new for 1 week
4. Compare results, fix discrepancies
5. Switch flag, remove old files

#### 2.2.2 Analysis Agent
**Files:**
- NEW: `apps/backend/app/agents/analysis.py`
- DEPRECATE: `competitive_analysis.py`, `procurement_analysis.py`

**Migration Steps:** Same as Discovery

#### 2.2.3 Report Agent
**Files:**
- NEW: `apps/backend/app/agents/report.py`
- DEPRECATE: `report_agent.py`, `report.py` (v1), `formatter_agent.py`, `portfolio_agent.py` (v2)

**Migration Steps:** Same pattern

#### 2.2.4 Orchestrator Enhancement
**Files:**
- MODIFY: `apps/backend/app/agents/orchestrator.py`
- DEPRECATE: `query_router.py`, `planner.py`, `validation.py`, `product_validation.py`, `conflict_resolution.py`
- DEPRECATE: `Chatbot_v2/agents/query_planner.py`

**Migration Steps:**
1. Add new methods to existing orchestrator
2. Route internally to new methods
3. Deprecate old files after validation

#### 2.2.5 New Agents (Knowledge Graph, Monitoring, Utility)
**Files:**
- NEW: `apps/backend/app/agents/knowledge_graph.py`
- NEW: `apps/backend/app/agents/monitoring.py`
- NEW: `apps/backend/app/agents/utility.py`

**Migration Steps:**
1. Build from scratch
2. Unit test independently
3. Integrate via orchestrator

---

## Phase 3: Database Migration (Critical Path)

### 3.1 Pre-Migration Checklist
- [ ] Neo4j schema deployed and indexed
- [ ] Cypher templates validated
- [ ] JSON backup verified (last 30 days)
- [ ] Rollback script tested
- [ ] Team on-call for migration window

### 3.2 One-Time JSON → Neo4j Import

```python
# Migration script: apps/backend/scripts/migrate_json_to_neo4j.py
# 1. Read all JSON files from Profolio Vault/knowledge
# 2. Transform to Neo4j nodes/relationships
# 3. Batch insert (1000 nodes/batch)
# 4. Create relationships
# 5. Verify counts match
# 6. Create verification report
```

**Validation Queries:**
```cypher
// Count nodes by label
MATCH (n) RETURN labels(n)[0] as label, count(*) as count

// Verify relationships
MATCH ()-[r]->() RETURN type(r) as rel, count(*) as count

// Check constraints
SHOW CONSTRAINTS

// Check indexes
SHOW INDEXES
```

### 3.3 Dual-Write Period (2 Weeks)
**Architecture:**
```
Write Path: App → Neo4j → (async) → JSON
Read Path:  App → Neo4j (primary) → JSON (fallback)
```

**Monitoring:**
- Write latency < 100ms
- Sync lag < 5 seconds
- Zero data loss events
- JSON fallback rate < 0.1%

### 3.4 Cutover Criteria
- [ ] 14 days dual-write with zero data loss
- [ ] All read queries hitting Neo4j (99.9%)
- [ ] JSON fallback never triggered in production
- [ ] Team sign-off

### 3.5 Post-Cutover
- [ ] JSON becomes read-only archive
- [ ] Reduce JSON sync frequency to daily
- [ ] Update documentation
- [ ] Celebrate 🎉

---

## Phase 4: Web Search Migration

### 4.1 New Search Service
- Deploy `search_service.py` alongside existing
- Feature flag: `USE_PARALLEL_SEARCH=true`
- A/B test: 10% traffic → 100% over 1 week

### 4.2 Fallback Chain Validation
```
Tavily (primary, 3s timeout)
    ↓ fail
Google CSE (fallback 1, 5s timeout)
    ↓ fail
Bing Search (fallback 2, 5s timeout)
    ↓ fail
Cached results (30-day TTL)
    ↓ empty
Graph-only response
```

---

## Phase 5: Frontend Migration

### 5.1 Toggle Component
```jsx
// New component: PortfolioModeToggle
// Location: Chatbar, not card expansion
// State: localStorage + session sync
```

### 5.2 Progress WebSocket
```python
# Backend: apps/backend/app/core/progress_tracker.py
# Frontend: WebSocket connection per session
# Events: stage_start, stage_progress, stage_complete, error
```

---

## Rollback Procedures

### Level 1: Feature Flag Rollback (Minutes)
```bash
# Disable new agents
export USE_NEW_DISCOVERY=false
export USE_NEW_ANALYSIS=false
export USE_NEW_REPORT=false
export USE_PARALLEL_SEARCH=false
export USE_NEO4J_PRIMARY=false
# Restart backend
```

### Level 2: Code Rollback (Hours)
```bash
git revert <merge-commit>
# Or checkout previous release tag
git checkout v1.0.0-stable
docker-compose up -d
```

### Level 3: Data Rollback (Hours)
```bash
# Neo4j: Restore from backup
neo4j-admin database restore neo4j --from-path=/backups/pre-migration

# JSON: Restore from versioned backup
rsync -av /backups/json/latest/ /data/json/
```

### Level 4: Full System Rollback (Day)
- Restore infrastructure from IaC
- Restore all databases from pre-migration snapshots
- DNS cutover to previous environment

---

## Validation Checklist (Per Phase)

### Phase 1 Validation
- [ ] Token tracker captures 100% of API calls
- [ ] Baseline metrics documented
- [ ] Cypher templates < 50ms p99
- [ ] Weekly pipeline runs successfully in staging

### Phase 2 Validation
- [ ] New discovery agent matches old output (95%+)
- [ ] New analysis agent matches old output (95%+)
- [ ] New report agent produces valid DOCX/MD
- [ ] Orchestrator routes correctly (confidence gates)
- [ ] All 8 agents pass unit tests
- [ ] Integration tests pass end-to-end

### Phase 3 Validation
- [ ] JSON → Neo4j import: 100% record count match
- [ ] Dual-write: 0 data loss events in 14 days
- [ ] Read latency: Neo4j < JSON (target)
- [ ] Fallback rate: < 0.1%

### Phase 4 Validation
- [ ] Parallel search latency < sequential
- [ ] Fallback chain tested (kill primary, verify fallback)
- [ ] Cache hit rate > 80% for repeat queries
- [ ] Summarization reduces tokens 50%+

### Phase 5 Validation
- [ ] Toggle persists across sessions
- [ ] Progress bar updates in real-time
- [ ] Token dashboard shows accurate data
- [ ] No frontend regressions

---

## Communication Plan

| Audience | Channel | Frequency |
|----------|---------|-----------|
| Engineering | Slack #gt2-migration | Daily standup |
| Stakeholders | Email | Weekly summary |
| On-call | PagerDuty | Incident only |
| Users | In-app banner | Major changes only |

---

## Success Criteria (Sign-off Required)

- [ ] **Engineering Lead:** All tests passing, no critical bugs
- [ ] **Architecture Review:** Design matches implementation
- [ ] **Performance:** Token usage < 1,500/query, latency < 10s
- [ ] **Operations:** Monitoring dashboards green, alerts configured
- [ ] **Product:** Frontend features working, user acceptance
- [ ] **Security:** No new vulnerabilities, secrets managed