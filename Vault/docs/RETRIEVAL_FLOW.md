# RETRIEVAL_FLOW.md

**Path:** `docs\RETRIEVAL_FLOW.md`

# Information Retrieval Flow

This document details the Information Retrieval (IR) processes for the OEM Portfolio Intelligence Agent, covering both the current baseline and the new standard agentic architecture.

---

## 1. Current Information Retrieval Process

### End-to-End Flow
```text
User Query
      │
      ▼
Query Preprocessing
      │
      ▼
Intent Detection
      │
      ▼
Retriever Selection
      │
      ├── Vector Search
      ├── Knowledge Graph Search
      ├── Structured Database Search
      └── Web Search
      │
      ▼
Document Ranking
      │
      ▼
Context Assembly
      │
      ▼
LLM Reasoning
      │
      ▼
Response Generation
```

### Retrieval Processing Steps
1. **Receive user query**
2. **Normalize query**
3. **Classify intent**
4. **Determine retrieval strategy**
5. **Fetch data from**: Vector DB, Neo4j, SQL Database, External Sources
6. **Rank retrieved information**
7. **Construct context window**
8. **Send context to LLM**
9. **Generate response**
10. **Format final output**

---

## 2. Standard Agentic Retrieval Architecture

In the proposed architecture, retrieval is dynamic and governed by specialized agents.

```text
User Query
     │
     ▼
Query Planner Agent
     │
     ▼
Retrieval Strategy Generator
     │
     ├── Semantic Search
     ├── Graph Search
     ├── SQL Search
     └── External Search
     │
     ▼
Context Aggregator
     │
     ▼
Validation Agent
     │
     ▼
Reasoning Agent
     │
     ▼
Portfolio Agent
     │
     ▼
Final Report
```

---

## 3. End-to-End Technical Process Flow (Agentic)

1. **Receive request**: Gateway receives incoming API call.
2. **Authenticate request**: Validate tokens/permissions.
3. **Create request context**: Initialize shared state for agents.
4. **Query Planner Agent creates execution plan**: Deconstructs the query.
5. **Orchestrator dispatches agents**: Routes tasks according to the plan.
6. **Agents perform retrieval**: Parallel search across Neo4j, Vector DB, etc.
7. **Context Aggregator merges information**: Deduplicates and collates findings.
8. **Validation Agent verifies data**: Fact-checking and hallucination prevention.
9. **Comparative Agent performs analysis**: Direct competitor comparisons.
10. **Portfolio Agent creates recommendations**: Strategic gap analysis.
11. **Formatter Agent builds final report**: Structures data for frontend.
12. **Response returned to frontend**: Final delivery.

---

## 4. Retrieval Timing Metrics

To ensure optimal performance, the following metrics must be documented and monitored for every request:

| Stage                | Metric Target / Status |
| -------------------- | ---------------------- |
| Embedding Generation | ms                     |
| Vector Search        | ms                     |
| Neo4j Query          | ms                     |
| SQL Query            | ms                     |
| Web Search           | ms                     |
| LLM Inference        | ms                     |
| Response Formatting  | ms                     |
| Total End-to-End     | ms                     |
