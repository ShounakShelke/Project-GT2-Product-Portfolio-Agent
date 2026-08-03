# AGENT_SPECIFICATIONS.md

**Path:** `docs\AGENT_SPECIFICATIONS.md`

# Agent Specifications

This document outlines the roles, responsibilities, and expected interactions of the distinct agents in the proposed Agentic Architecture.

## Agent Roster

### 1. Agent Orchestrator
* **Role**: The central coordinator.
* **Responsibilities**:
  * Receives the parsed intent and execution plan.
  * Dispatches sub-agents (Research, KG, Retrieval).
  * Manages timeouts, retries, and error handling.
  * Ensures data flow between sequential agents.

### 2. Query Planner Agent
* **Role**: The strategist.
* **Responsibilities**:
  * Deconstructs complex user queries into sub-tasks.
  * Determines the required retrieval strategies (Graph vs. Vector vs. SQL).
  * Passes a formal execution plan to the Orchestrator.

### 3. Research Agent
* **Role**: The external investigator.
* **Responsibilities**:
  * Performs live web searches when internal data is insufficient or stale.
  * Scrapes and summarizes external market data.

### 4. Knowledge Graph (KG) Agent
* **Role**: The relationship expert.
* **Responsibilities**:
  * Interfaces directly with Neo4j.
  * Navigates multi-hop relationships between OEMs, products, and components.
  * Extracts sub-graphs relevant to the current query context.

### 5. Retrieval Agent
* **Role**: The semantic searcher.
* **Responsibilities**:
  * Interfaces with the Vector Database.
  * Performs semantic similarity searches on unstructured documents and manuals.
  * Generates embeddings for dynamic queries.

### 6. Validation Agent
* **Role**: The fact-checker.
* **Responsibilities**:
  * Reviews the aggregated context from all retrieval agents.
  * Identifies contradictions or hallucinations.
  * Flags low-confidence data points before they reach the reasoning agents.

### 7. Comparative Agent
* **Role**: The benchmarker.
* **Responsibilities**:
  * Analyzes data points between specific OEMs and Competitors.
  * Highlights feature parity, advantages, and disadvantages.

### 8. Portfolio Agent
* **Role**: The strategic advisor.
* **Responsibilities**:
  * Identifies portfolio gaps.
  * Maps product variants.
  * Generates actionable product recommendations.
  * *(See `PORTFOLIO_AGENT.md` for full specification)*

### 9. Report Formatter Agent
* **Role**: The presenter.
* **Responsibilities**:
  * Takes the structured JSON/text output from the analytical agents.
  * Formats it into Markdown, HTML, or specific JSON schemas required by the React Frontend.
