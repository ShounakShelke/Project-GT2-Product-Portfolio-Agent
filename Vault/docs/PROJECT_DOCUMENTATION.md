# PROJECT_DOCUMENTATION.md

**Path:** `docs\PROJECT_DOCUMENTATION.md`

# Project Documentation

# 1. Project Overview

## Project Name

OEM Portfolio Intelligence Agent (Agentic AI System)

## Purpose

An AI-powered system that:

* Retrieves information about OEMs and competitors
* Performs research and validation
* Stores structured knowledge
* Generates portfolio analysis
* Produces reports and recommendations

Current architecture is transitioning from a monolithic pipeline to a fully Agentic AI architecture while preserving existing APIs and outputs.

---

# 2. Current System Architecture (As-Is)

```text
User Query
     │
     ▼
Frontend (React)
     │
     ▼
FastAPI Backend
     │
     ▼
Main Chatbot Pipeline
     │
     ├── Query Understanding
     ├── Information Retrieval
     ├── Validation
     ├── Analysis
     ├── Report Generation
     └── Response Formatting
```

## Current Components

### Frontend

* React
* TailwindCSS
* Vite

### Backend

* FastAPI
* Python

### Databases

* SQLite
* Neo4j (under integration)

### AI Components

* LLM
* RAG Pipeline
* Embedding Model
* Knowledge Graph

---

# 3. Current Information Retrieval Process

## End-to-End Flow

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

---

# Retrieval Processing Steps

## Step 1

Receive user query.

## Step 2

Normalize query.

## Step 3

Classify intent.

## Step 4

Determine retrieval strategy.

## Step 5

Fetch data from:

* Vector DB
* Neo4j
* SQL Database
* External Sources

## Step 6

Rank retrieved information.

## Step 7

Construct context window.

## Step 8

Send context to LLM.

## Step 9

Generate response.

## Step 10

Format final output.

---

# Retrieval Timing Metrics

Document and monitor:

| Stage                | Metric |
| -------------------- | ------ |
| Embedding Generation | ms     |
| Vector Search        | ms     |
| Neo4j Query          | ms     |
| SQL Query            | ms     |
| Web Search           | ms     |
| LLM Inference        | ms     |
| Response Formatting  | ms     |
| Total End-to-End     | ms     |

---

# 4. Orchestration Architecture

## Current Orchestration

```text
Frontend
   │
   ▼
FastAPI
   │
   ▼
Main Pipeline Controller
```

Current limitation:

* Single orchestrator
* Sequential execution
* Limited observability
* Limited scalability

---

# 5. Proposed Standard Agentic Architecture (To-Be)

```text
                        ┌──────────────────┐
                        │      User        │
                        └────────┬─────────┘
                                 │
                                 ▼
                    ┌──────────────────────┐
                    │   API Gateway Layer  │
                    └────────┬─────────────┘
                             │
                             ▼
                    ┌──────────────────────┐
                    │   Agent Orchestrator │
                    └────────┬─────────────┘
                             │
       ┌─────────────────────┼─────────────────────┐
       │                     │                     │
       ▼                     ▼                     ▼
Query Planner        Research Agent      KG Agent
       │                     │                     │
       ▼                     ▼                     ▼
Validation Agent    Retrieval Agent    Neo4j Graph
       │                     │
       ▼                     ▼
Comparative Agent    Vector Database
       │
       ▼
Portfolio Agent
       │
       ▼
Report Formatter Agent
       │
       ▼
Frontend Response
```

---

# 6. Standard Information Retrieval Architecture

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

# 7. End-to-End Technical Process Flow

## Stage 1

Receive request.

## Stage 2

Authenticate request.

## Stage 3

Create request context.

## Stage 4

Query Planner Agent creates execution plan.

## Stage 5

Orchestrator dispatches agents.

## Stage 6

Agents perform retrieval.

## Stage 7

Context Aggregator merges information.

## Stage 8

Validation Agent verifies data.

## Stage 9

Comparative Agent performs analysis.

## Stage 10

Portfolio Agent creates recommendations.

## Stage 11

Formatter Agent builds final report.

## Stage 12

Response returned to frontend.

---

# 8. Recommended Observability

## Metrics

* Request ID
* Agent execution time
* Retrieval time
* Neo4j query time
* Vector search time
* LLM token usage
* Memory usage
* Total latency

---

# 9. Current Project Status

## Completed

* Agentic Architecture migration plan
* Sentiment analysis framework
* Neo4j import scripts
* Knowledge Graph research
* GraphRAG research
* Databricks research
* Portfolio analysis pipeline
* Documentation

## In Progress

* Neo4j infrastructure configuration
* Query optimization
* End-to-end testing
* Agent orchestration implementation

## Pending

* full multi-agent execution
* Monitoring dashboards
* Production deployment
* Performance benchmarking

---

# 10. Portfolio Agent Documentation

## Responsibilities

* Portfolio gap analysis
* Competitor comparison
* Variant mapping
* Product recommendation
* Strategic insights
* Final report generation

---

# Portfolio Agent Input

```json
{
  "oem": "",
  "products": [],
  "competitors": [],
  "market_data": {},
  "knowledge_graph_context": {},
  "retrieval_context": {}
}
```

---

# Portfolio Agent Output

```json
{
  "summary": "",
  "gaps": [],
  "recommendations": [],
  "competitor_analysis": [],
  "next_actions": []
}
```

---

# Prompt for Portfolio Agent

```text
You are an expert OEM Portfolio Analysis Agent.

Your responsibilities:

1. Analyze OEM products and variants.
2. Compare against competitors.
3. Identify portfolio gaps.
4. Generate recommendations.
5. Use Knowledge Graph relationships.
6. Use retrieved documents as evidence.
7. Produce structured JSON output.

Inputs:
- OEM Information
- Product Data
- Competitor Data
- Knowledge Graph Context
- Retrieval Context

Output:
- Executive Summary
- Portfolio Gaps
- Competitor Comparison
- Strategic Recommendations
- Suggested Actions
- Confidence Scores

Always explain the reasoning behind every recommendation and cite the source information used.
```

---

# 11. Future Architecture Roadmap

Phase 1:

* Agentic orchestration

Phase 2:

* GraphRAG integration

Phase 3:

* Distributed execution

Phase 4:

* Monitoring and observability

Phase 5:

* Production deployment
