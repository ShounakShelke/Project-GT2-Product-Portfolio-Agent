# GT2 Architecture Decision Records (ADRs)

## ADR-001: Neo4j-First Architecture

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

The GT2 project requires deterministic, relationship-aware retrieval for commercial vehicle product comparisons. Traditional RAG and vector-only approaches introduce hallucination risks and cannot reliably answer multi-hop queries (e.g., "Show me all Tata EV trucks that compete with Mahindra electric models under ₹15 lakh").

### Decision

- **Neo4j** will be the **primary source of truth** for structured product data
- **JSON** will serve as **backup/secondary store** for portability and offline access
- **SQLite** will store **operational metadata** (token logs, session data, cache indices)
- Migration will use a **dual-write strategy** until validation is complete
- Direct Cypher writes from arbitrary components are **prohibited** — all Neo4j operations must go through Python service layer

### Consequences

**Positive:**
- Deterministic retrieval eliminates hallucinations
- Graph traversal is faster than LLM reasoning for relationship queries
- Token usage reduced by 50-80% via context compression
- Scalable to millions of entities

**Negative:**
- Requires Neo4j expertise (Cypher queries)
- Initial setup complexity
- Migration risk during transition

**Mitigation:**
- Maintain JSON as fallback during validation period
- Predefined Cypher templates library
- Extensive testing before full cutover

---

## ADR-002: Retrieval-First, LLM-Last

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

LLMs should not be used for fact retrieval. They are expensive, non-deterministic, and introduce hallucination risks. Facts should be retrieved from structured sources first.

### Decision

**Retrieval Hierarchy (strict order):**
1. In-memory cache (highest priority)
2. Neo4j (via Python APIs)
3. JSON secondary store
4. Predefined Cypher templates
5. Validated LLM-generated Cypher (last resort)
6. Web search (only if graph lacks data)
7. LLM reasoning (only when deterministic retrieval fails)

### Consequences

**Positive:**
- Token usage minimized
- Responses are deterministic and verifiable
- Latency reduced (graph queries < LLM inference)
- Cost reduction (fewer LLM calls)

**Negative:**
- Requires robust graph schema design
- Initial graph population effort
- Graph updates require careful sync logic

**Mitigation:**
- Weekly automated OEM data sync
- Freshness engine to prevent redundant searches
- Confidence gate (80%/95% thresholds)

---

## ADR-003: Provider Abstraction Layer

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

Hardcoding LLM providers (Gemini, Groq) creates vendor lock-in and makes future provider changes difficult. The system should support multiple providers with minimal code changes.

### Decision

Create a **unified LLM provider interface** with concrete implementations:

```python
class LLMProvider(Protocol):
    async def chat(self, messages: List[Message]) -> str: ...
    async def embed(self, texts: List[str]) -> List[List[float]]: ...
    def get_token_count(self, text: str) -> int: ...
```

**Supported Providers:**
- Google Gemini
- Groq (Llama, Mixtral)
- NVIDIA Nemotron
- Ollama (local models)
- OpenRouter (aggregator)
- Hugging Face Inference API

### Consequences

**Positive:**
- Easy provider switching
- Cost optimization (route to cheapest capable model)
- Fallback resilience (if one provider fails, try another)
- Future-proof architecture

**Negative:**
- Initial abstraction layer complexity
- Each provider requires implementation
- Testing matrix multiplies (n providers × n features)

**Mitigation:**
- Start with 2 providers (Gemini + Groq)
- Add providers incrementally
- Provider-agnostic prompt templates
- Unified error handling

---

## ADR-004: Agent Consolidation Strategy

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

The current architecture has 27+ agent files with overlapping responsibilities. This creates maintenance overhead, latency bottlenecks, and confusion about ownership.

### Decision

- **Audit first** — Analyze all 27+ agents before merging
- **Merge only after audit** — Some agents may have distinct responsibilities
- **Target: Up to 8 logical agents** (not rigidly 8)
- **Merge criteria:**
  - Same responsibility domain
  - Overlapping input/output
  - Can be combined without losing cohesion
- **Archive, don't delete** — `Chatbot_v2/` → `archive/` first
- **Remove only after** feature parity + regression testing

### Proposed Agent Groups (tentative, to be validated by audit):

1. **Orchestrator** — Routing, planning, confidence gate
2. **Retrieval & Knowledge** — Neo4j/JSON/SQLite operations
3. **Research** — Web search, crawling, freshness check
4. **Analysis & Reasoning** — Benchmarking, procurement, deep reasoning
5. **Report Generation** — Formatting, DOCX/Markdown export
6. **Knowledge Graph Management** — Schema, sync, weekly updates
7. **Monitoring & Token Management** — Token tracking, budgets, analytics
8. **System Utility** — Progress tracking, error handling, health checks

### Consequences

**Positive:**
- Reduced complexity
- Clearer ownership
- Lower latency (fewer hops)
- Easier testing

**Negative:**
- Larger agent files (potential code smells)
- Risk of over-consolidation
- Requires careful refactoring

**Mitigation:**
- Modular design within agents (services, helpers)
- High cohesion, low coupling
- Code reviews for each merge

---

## ADR-005: Feature Flags for Risky Features

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

Several high-risk features (Neo4j-first, parallel search, token monitoring) should be opt-in during rollout to enable gradual validation and easy rollback.

### Decision

Implement **feature flags** for:
- New retrieval engine
- New agent consolidation
- Neo4j-first mode
- Parallel web search
- Token monitoring
- Weekly auto-updates

**Flag implementation:**
- Use environment variables (`FEATURE_RETRIEVAL_V2=true`)
- Or centralized config service
- Default to `false` for risky features
- Allow runtime toggling (no redeploy)

### Consequences

**Positive:**
- Gradual rollout without full cutover
- Easy rollback if issues detected
- A/B testing capability
- Risk mitigation

**Negative:**
- Flag management complexity
- Code paths multiply (flag on/off)
- Documentation overhead

**Mitigation:**
- Centralized flag registry
- Automated flag cleanup after stabilization
- Feature flag dashboard

---

## ADR-006: Token Budget System

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

Uncontrolled token usage leads to cost overruns and API quota exhaustion. The system needs explicit token budgets and monitoring.

### Decision

**Token Budget Tiers:**
- **Soft limit:** Warning threshold (e.g., 80% of budget)
- **Hard limit:** Refusal threshold (e.g., 100% of budget)
- **Per-query budget:** Max tokens per query (configurable)
- **Per-user budget:** Daily/monthly limits
- **Per-agent budget:** Cap per agent type

**Actions on budget breach:**
- Soft limit → Log warning, continue
- Hard limit → Refuse query, suggest retry next day
- Auto-route to cheaper model if available

### Consequences

**Positive:**
- Cost predictability
- Prevents quota exhaustion
- Encourages token-efficient prompts
- Dashboard-ready analytics

**Negative:**
- May limit complex queries
- Requires careful budget calibration
- User experience impact if too restrictive

**Mitigation:**
- Start with generous budgets
- Monitor and adjust based on usage
- Allow user upgrades (premium tiers)

---

## ADR-007: Performance Budgets

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

Without explicit performance targets, the system may drift into unacceptable latency and accuracy levels over time.

### Decision

**Performance Budgets (non-negotiable):**

| Metric | Target | Measurement |
|--------|--------|-------------|
| Cypher query latency | < 300 ms | p95 latency |
| Cache hit rate | > 70% | Weekly average |
| Retrieval accuracy | > 95% | Manual validation |
| Token reduction | ≥ 50% | vs. baseline |
| LLM fallback rate | < 10% | % queries needing research |
| Response latency | < 10 seconds | End-to-end p95 |
| Weekly update success | > 99% | Automated job logs |

### Consequences

**Positive:**
- Clear success criteria
- Performance regression detection
- Optimization priorities defined
- Stakeholder transparency

**Negative:**
- Requires instrumentation
- May constrain design choices
- Continuous monitoring overhead

**Mitigation:**
- Automated performance tests
- Dashboard for real-time metrics
- Alerting on threshold breaches

---

## ADR-008: Definition of Done (DoD)

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

"Done" should mean more than "code written." Each feature must meet consistent quality standards before merging.

### Decision

**Definition of Done:**

1. **Code Quality**
   - [ ] Type hints on all functions
   - [ ] Docstrings (Google style)
   - [ ] Passes linting (ruff/flake8)
   - [ ] Passes type checking (mypy)

2. **Testing**
   - [ ] Unit tests for critical paths (80-90% coverage target)
   - [ ] Integration tests for end-to-end flows
   - [ ] Performance tests for latency-sensitive code
   - [ ] All tests passing in CI

3. **Documentation**
   - [ ] README updated (if public API)
   - [ ] ADR created (if major design decision)
   - [ ] Inline comments for complex logic
   - [ ] Changelog entry

4. **Validation**
   - [ ] Manual testing completed
   - [ ] Edge cases handled
   - [ ] Error messages user-friendly
   - [ ] Security review (if applicable)

5. **Deployment**
   - [ ] Feature flag added (if risky)
   - [ ] Rollback plan documented
   - [ ] Monitoring/alerting configured
   - [ ] No breaking changes (or migration plan)

### Consequences

**Positive:**
- Consistent quality across codebase
- Reduces technical debt
- Clear expectations for contributors
- Faster onboarding

**Negative:**
- Slower initial development
- May feel bureaucratic
- Requires discipline

**Mitigation:**
- Automate where possible (linting, tests)
- DoD checklist in PR template
- Regular DoD audits

---

## ADR-009: Progress Tracking UI

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

Users need visibility into long-running operations (e.g., deep research, weekly updates). Silent processing creates poor UX.

### Decision

**Progress Tracking Requirements:**
- Real-time progress bar on frontend
- WebSocket or Server-Sent Events (SSE) for live updates
- Stages visible: "Searching sources..." → "Processing..." → "Generating report..."
- Estimated time remaining
- Error messages with recovery options

### Consequences

**Positive:**
- Better user experience
- Reduced support tickets ("is it stuck?")
- Transparency in processing
- Perceived performance improvement

**Negative:**
- Additional backend complexity
- WebSocket management overhead
- Frontend integration effort

**Mitigation:**
- Use FastAPI `StreamingResponse` for SSE
- Reuse existing progress tracker module
- Fallback to polling if WebSocket fails

---

## ADR-010: Portfolio Format Toggles

**Status**: Accepted  
**Date**: 2026-07-27  
**Deciders**: Architecture Team

### Context

Different users need different response lengths. Some want quick summaries (Flash), others want comprehensive reports (Max).

### Decision

**Portfolio Format Toggles:**
- **Portfolio-Flash:** < 500 tokens, bullet points, tables only (max 3)
- **Portfolio(Max):** Unlimited, detailed analysis, full tables, citations
- **Toggle location:** Chatbar (not card expansion)
- **Default:** Flash (faster, lower cost)

### Consequences

**Positive:**
- User choice in response depth
- Cost control (Flash = cheaper)
- Faster responses for quick queries
- Flexibility for deep research

**Negative:**
- Prompt template complexity (2 formats)
- Potential user confusion
- Testing matrix doubles

**Mitigation:**
- Clear UI labels
- Default to Flash
- Documentation on when to use each

---

# End of ADRs
