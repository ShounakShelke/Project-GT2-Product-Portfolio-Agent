# GT2 Refactoring — Testing Plan

## Testing Philosophy
**"Test the critical path, automate the rest, validate continuously"**

---

## Test Strategy by Layer

### Unit Tests (Target: 80-90% coverage on critical modules)

#### Critical Modules (Must have 90%+)
| Module | File | Key Tests |
|--------|------|-----------|
| Token Tracker | `token_tracker.py` | Budget enforcement, aggregation, export |
| Cypher Templates | `cypher_templates.py` | Parameter validation, query structure |
| Retrieval Engine | `engine.py` | Confidence calculation, fallback logic |
| Context Builder | `context_builder.py` | Deduplication, compression, ranking |
| Sync Service | `sync_service.py` | Conflict detection, rollback, JSON sync |
| Freshness Engine | `freshness_engine.py` | Cache hit/miss, TTL expiry |
| Provider Abstraction | `llm_service.py` | Fallback routing, token counting |

#### Standard Modules (80% target)
- Agent implementations
- Search service
- Weekly update task
- Progress tracker

#### Non-Critical (Coverage optional)
- Utility functions
- CLI scripts
- Documentation generators

### Integration Tests (End-to-End Flows)

#### Test Scenario 1: High Confidence Query (Flash Mode)
```
User Query: "Tata Ace EV specifications"
Expected:
1. Orchestrator decomposes → intent: spec, entity: Tata Ace EV
2. Retrieval finds in Neo4j → confidence 98%
3. Confidence gate: bypass discovery (≥95%)
4. Context builder compresses → <500 tokens
5. Portfolio agent formats Flash → <500 tokens output
6. Token tracker logs all calls
7. Progress: Retrieving → Formatting → Complete
```

#### Test Scenario 2: Low Confidence Query (Discovery Triggered)
```
User Query: "Compare new Mahindra electric pickup vs Tata"
Expected:
1. Orchestrator decomposes → intent: compare, entities: [Mahindra, Tata]
2. Retrieval finds Tata (95%) but Mahindra missing (40%) → avg 67%
3. Confidence gate: trigger discovery (<80%)
4. Discovery: parallel search Tavily+Google+Bing
5. Freshness: Mahindra data cached? No → fetch
6. Sync: new Mahindra data → Neo4j + JSON
7. Context builder merges → compressed context
8. Analysis agent: competitive benchmarking
9. Portfolio agent formats Max → detailed comparison
10. Token tracker: all API calls logged
```

#### Test Scenario 3: Weekly Update Pipeline
```
Trigger: Cron (Sunday 2 AM)
Expected:
1. Fetch OEM sources (configured list)
2. Detect changes vs Neo4j
3. Incremental upsert changed nodes
4. Conflict resolution: newer timestamp wins
5. JSON sync after Neo4j commit
6. Audit log: records processed, updated, failed
7. Alert if failure rate > 1%
```

#### Test Scenario 4: LLM Provider Fallback
```
Scenario: Gemini API returns 503
Expected:
1. LLM service catches error
2. Routes to Groq (next in priority)
3. Retries with same prompt
4. Logs fallback event
5. Token tracker records Groq usage
6. Response returned normally
```

#### Test Scenario 5: Budget Enforcement
```
Scenario: User hits daily token limit
Expected:
1. Token tracker checks budget pre-query
2. Soft limit (80%): warning logged, query proceeds
3. Hard limit (100%): query refused, friendly error
4. Suggestion: "Retry tomorrow" or "Upgrade plan"
5. Admin dashboard shows budget breach
```

### Performance Tests

| Test | Tool | Threshold |
|------|------|-----------|
| Cypher query latency | Locust/k6 | p95 < 300ms |
| Retrieval engine throughput | Locust | > 50 QPS |
| Context builder compression | pytest-benchmark | > 70% reduction |
| Parallel search latency | k6 | < 5s p95 |
| Token tracker overhead | pytest-benchmark | < 5ms/call |
| Weekly update duration | Manual | < 30 min |
| End-to-end latency | Playwright | < 10s p95 |

### Chaos Tests

| Scenario | Expected Behavior |
|----------|-------------------|
| Neo4j primary down | Read from JSON fallback, alert |
| All LLM providers down | Return cached response or error |
| Web search all down | Graph-only response |
| Token tracker DB down | Buffer in memory, flush on recovery |
| Weekly update fails mid-way | Rollback, alert, retry next week |

---

## Test Infrastructure

### CI Pipeline (GitHub Actions / GitLab CI)

```yaml
# .github/workflows/test.yml
stages:
  - lint        # ruff, mypy, black --check
  - unit        # pytest -m unit --cov=app --cov-fail-under=80
  - integration # pytest -m integration (requires Neo4j test instance)
  - performance # k6 scripts (nightly)
  - security    # bandit, safety, trivy
```

### Test Data Management

```python
# conftest.py
@pytest.fixture(scope="session")
def neo4j_test_db():
    # Spin up Neo4j test container
    # Load minimal fixture data
    # Yield driver
    # Teardown

@pytest.fixture
def mock_llm():
    # Return mock that tracks calls
    # Returns predictable responses
```

### Test Coverage Reporting

- **Codecov** integration
- **Per-module** coverage breakdown
- **Trend tracking** over time
- **PR gate**: coverage must not decrease

---

## Test Scenarios by Feature

### Token Monitoring
- [ ] Track input/output tokens per call
- [ ] Aggregate by model/agent/user/session
- [ ] Daily/weekly/monthly rollups correct
- [ ] Budget warning at 80%
- [ ] Budget refusal at 100%
- [ ] Auto-route to cheaper model on soft limit
- [ ] JSON export format valid
- [ ] Concurrent request safety

### Agent Consolidation
- [ ] Discovery: parallel search executes
- [ ] Discovery: freshness cache works
- [ ] Discovery: summarization reduces tokens
- [ ] Analysis: benchmarking produces tables
- [ ] Analysis: procurement scoring works
- [ ] Report: Flash mode < 500 tokens
- [ ] Report: Max mode detailed
- [ ] Report: DOCX export valid
- [ ] Orchestrator: confidence gates correct
- [ ] Orchestrator: progress events emitted
- [ ] KG Agent: weekly update runs
- [ ] KG Agent: conflict detection works
- [ ] Monitoring: metrics collected
- [ ] Utility: WebSocket progress works

### Neo4j Migration
- [ ] JSON import: all nodes created
- [ ] JSON import: all relationships created
- [ ] Constraints enforced
- [ ] Indexes used (EXPLAIN query)
- [ ] Dual-write: Neo4j + JSON in sync
- [ ] Read fallback: JSON when Neo4j down
- [ ] Cypher templates: all return results
- [ ] Retrieval order: cache → Neo4j → JSON → Web

### Web Search
- [ ] Parallel execution (not sequential)
- [ ] Tavily primary works
- [ ] Google fallback on Tavily fail
- [ ] Bing fallback on Google fail
- [ ] Deduplication removes duplicates
- [ ] Summarization reduces tokens 50%+
- [ ] Freshness: 30-day cache respected
- [ ] Cache hit rate > 80% for repeat

### Frontend
- [ ] Toggle: Flash/Max persists
- [ ] Toggle: affects response format
- [ ] Progress: WebSocket connects
- [ ] Progress: stages update real-time
- [ ] Token dashboard: charts render
- [ ] Token dashboard: filters work

---

## Acceptance Criteria

### Must Pass Before Merge
- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Coverage ≥ 80% critical modules
- [ ] No critical/security lint issues
- [ ] Performance benchmarks within threshold

### Must Pass Before Release
- [ ] All chaos tests pass
- [ ] Load test: 100 concurrent users < 10s p95
- [ ] Soak test: 1 hour sustained load
- [ ] Rollback procedure tested
- [ ] Documentation updated

### Must Pass Before Cutover
- [ ] 14 days dual-write zero data loss
- [ ] All read queries hit Neo4j
- [ ] JSON fallback rate < 0.1%
- [ ] Team sign-off obtained

---

## Test Maintenance

- **Add tests** for every bug fix (regression)
- **Review coverage** quarterly
- **Remove flaky tests** or fix within 1 sprint
- **Update fixtures** when schema changes
- **Document** integration test setup for new team members