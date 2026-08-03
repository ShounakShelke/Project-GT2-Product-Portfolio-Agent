# GT2 Engineering Handbook v1.0

> **Purpose**
>
> This document is the master implementation specification for GT2. Any coding
> agent (Claude Code, OpenCode, Gemini CLI, etc.) must treat this document as
> the primary source of truth before making architectural or implementation
> decisions.

---

# 1. Project Mission

GT2 is an AI Product Portfolio Intelligence Platform for OEMs.

Core capabilities:

- Product Portfolio Intelligence
- Competitive Intelligence
- Knowledge Graph (Neo4j)
- GraphRAG
- Deep Research
- Market Intelligence
- Dealer Intelligence
- Report Generation
- Recommendation Engine
- Analytics Dashboard

## Success Criteria

- Retrieval-first architecture
- Graph-first reasoning
- Minimal token usage
- Modular services
- Production-ready codebase
- Extensible to additional OEMs

---

# 2. AI Constitution

1. Retrieval before generation.
2. Graph before vector search.
3. Deterministic before probabilistic.
4. LLMs are planners, not databases.
5. Cache before compute.
6. Never duplicate functionality.
7. One responsibility per module.
8. Every LLM call must be measurable.
9. Performance is a feature.
10. Documentation is part of implementation.

---

# 3. Locked Architectural Decisions

These decisions MUST NOT be revisited.

- Neo4j = Primary knowledge database
- JSON = Synchronised backup
- SQLite = Metadata, sessions, monitoring
- Retrieval-first
- GraphRAG-first
- Python owns writes
- Repository pattern for DB access
- Async-first backend
- Modular architecture
- SOLID principles

---

# 4. Target Architecture

Repository
↓
Backend Services
↓
Knowledge Layer
↓
GraphRAG
↓
Reasoning Layer
↓
Reporting
↓
Frontend

Backend technologies

- FastAPI
- Neo4j
- SQLite
- JSON
- Vector DB
- React
- Vite

---

# 5. Retrieval Pipeline

Execution order:

1. Memory Cache
2. Neo4j
3. JSON
4. SQLite
5. Vector Search
6. Web Search
7. LLM

Never reverse this order without justification.

---

# 6. LLM Routing

Small tasks:
- Local Qwen

Medium tasks:
- Gemini Flash / Groq

Complex tasks:
- Gemini Pro / Claude (if available)

Fallback:
- Any compatible provider

---

# 7. Folder Design

apps/
    backend/
    frontend/
docs/
knowledge/
reports/
tests/

No duplicate implementations.

---

# 8. Implementation Roadmap

## Phase 0
- Audit repository
- Remove dead code
- Remove duplicate agents
- Validate dependencies

Exit:
- Clean repository

## Phase 1
- Merge agents
- Define interfaces
- Dependency injection

Exit:
- Stable architecture

## Phase 2
- Neo4j
- Graph schema
- Sync engine
- JSON mirror

Exit:
- Stable knowledge layer

## Phase 3
- Retrieval engine
- Confidence routing
- Cache

Exit:
- Retrieval-first pipeline

## Phase 4
- Research pipeline
- Search
- Summarisation

Exit:
- End-to-end research

## Phase 5
- Portfolio Intelligence
- Competitor analysis
- Recommendation engine

Exit:
- Product intelligence operational

## Phase 6
- Reporting
- DOCX
- Dashboard
- Export

Exit:
- Reports generated automatically

## Phase 7
- Testing
- Profiling
- Monitoring
- Deployment

Exit:
- Production ready

---

# 9. Coding Standards

Always

- SOLID
- Type hints
- Async where beneficial
- Dependency Injection
- Repository Pattern
- Configuration driven
- Reusable components

Never

- Global state
- Circular dependencies
- Hidden side effects
- Duplicate logic

---

# 10. Testing Requirements

Every module must include:

- Unit tests
- Integration tests
- Failure tests
- Performance validation

---

# 11. Token Optimisation

Priorities:

- Reduce LLM calls
- Cache prompts
- Cache Cypher
- Cache search
- Reuse embeddings
- Prefer retrieval

---

# 12. Definition of Done

A feature is complete only when:

- Code implemented
- Tests pass
- Documentation updated
- Performance checked
- Token impact reviewed
- No duplicated logic
- Progress tracker updated

---

# 13. Instructions for Coding Agents

Before changing code:

1. Read this document.
2. Understand the current phase.
3. Search for existing implementation.
4. Reuse before creating.
5. Preserve locked decisions.
6. Implement incrementally.
7. Write tests.
8. Update documentation.
9. Update progress.

Do NOT:
- Rewrite working modules.
- Rename public APIs unnecessarily.
- Change architecture without explicit approval.
- Increase token usage without measurable benefit.

---

# 14. Future Roadmap

- Dealer Intelligence
- Procurement Intelligence
- Forecasting
- Multi-OEM support
- MCP integration
- Offline LLM support
- Multi-agent workflows
- Advanced analytics
