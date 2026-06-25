# Agentic Architecture Migration Plan

## Current Architecture

The existing Product Portfolio Agent operates as a monolithic, multi-step sequential pipeline:
1.  **Orchestrator** (`product_portfolio_agent.py`): The main entry point coordinating cache reads, LLM requests, and data fetching.
2.  **Retrieval** (`search_pipeline.py`): Performs concurrent searches (Tavily, DuckDuckGo) and compiles raw HTML/text into context blocks.
3.  **Synthesis** (`llm_formatter.py`): Uses Gemini/Claude to extract structured JSON data, identify upcoming models, and generate basic segment comparisons.
4.  **Storage** (`knowledge_base.py`): Caches raw responses into a PostgreSQL/Delta Lake database.

**Limitations**:
-   High coupling: A failure in one section can crash the entire pipeline.
-   Rigid execution: The pipeline executes synchronously section-by-section.
-   Limited Reasoning: Uses LLMs merely as parsers, lacking continuous evaluation or reflection to validate data.

---

## Proposed Agentic Architecture

The new architecture shifts from a rigid script to an interactive multi-agent system, where specialized agents communicate, delegate tasks, and iteratively solve problems.

### Data Flow

```text
User
 ↓
Portfolio Agent
 ↓
Query Planner Agent
 ↓
Research Agent
 ↓
Validation Agent
 ↓
Knowledge Graph Agent
 ↓
Portfolio Generation Agent
 ↓
Comparative Analysis Agent
 ↓
Report Formatter Agent
```

### Agent Responsibilities

#### Query Planner Agent
* Determine required tasks.
* Decide retrieval strategies.

#### Research Agent
* Search APIs.
* Discover new sources.
* Run Crawlee crawlers.

#### Validation Agent
* Data validation.
* Conflict resolution.
* Source ranking.

#### Knowledge Graph Agent
* Neo4j synchronization.
* Relationship extraction.

#### Comparative Analysis Agent
* Tata comparison.
* Gap analysis.
* Recommendations.

#### Portfolio Generator Agent
* Final report generation.

#### Report Formatter Agent
* PDF/Markdown generation.

---

## Migration Plan

To ensure zero downtime and 100% backward compatibility, the migration will be executed as follows:

1.  **Which Modules Remain Unchanged**:
    -   `config.py` (Constants and API keys).
    -   `company_websites.json` (Static maps).
    -   `knowledge_base.py` (Cache mechanisms will be adapted but structurally similar).
2.  **Which Modules Become Agents**:
    -   `search_pipeline.py` → **Research Agent**.
    -   `llm_formatter.py` → **Comparative Analysis Agent** and **Portfolio Generator Agent**.
    -   `product_portfolio_agent.py` → **Portfolio Agent** (Orchestrator).
3.  **Backward Compatibility Guarantee**:
    -   The `generate_product_portfolio(company_name)` function signature in `product_portfolio_agent.py` will remain exactly the same.
    -   It will continue to return a `ProductPortfolioResult` object containing the same 6 subsections. Internally, the function will spawn the necessary sub-agents and await their responses before assembling the `ProductPortfolioResult`.

---

## Desired Approach

```text
Search API
      ↓
Discover URLs
      ↓
company_sources.json cache
      ↓
Crawlee (Python)
      ↓
Extraction
      ↓
Validation
      ↓
PostgreSQL
      ↓
Neo4j
      ↓
Embeddings
      ↓
Portfolio Generator
```

---

## Output Report Requirements

* Portfolio Report
* Comparative Analysis
* Segment Assessment
* Recommendation Engine
* Sentiment Analysis
* Knowledge Graph Insights
