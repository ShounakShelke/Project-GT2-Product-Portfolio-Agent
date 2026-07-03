# System Architecture Overview

This document describes the architectural transition of the OEM Portfolio Intelligence Agent system.

## 1. Current System Architecture (As-Is)

The current architecture follows a traditional, sequential monolith pattern where a central controller manages the flow of execution.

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

### Current Components
* **Frontend**: React, TailwindCSS, Vite
* **Backend**: FastAPI, Python
* **Databases**: SQLite, Neo4j (under integration)
* **AI Components**: LLM, RAG Pipeline, Embedding Model, Knowledge Graph

### Current Orchestration Limitations
Currently, execution is managed by a single pipeline controller.
* Single orchestrator point of failure
* Sequential, blocking execution
* Limited observability into intermediate states
* Limited scalability for complex reasoning tasks

---

## 2. Proposed Agentic Architecture (To-Be)

The proposed architecture moves to a fully agentic model where specialized, autonomous agents handle specific domains of the workflow.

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

### Key Enhancements
* **Decoupled Responsibilities**: Each agent is an expert in its domain.
* **Parallel Execution**: Research, Retrieval, and KG Agents can operate concurrently.
* **Resilience**: Failure in one branch can be caught and handled by the Orchestrator without crashing the pipeline.
