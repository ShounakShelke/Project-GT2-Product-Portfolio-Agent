# QUERY_FLOW.md

**Path:** `archive\Agent Chatbot\QUERY_FLOW.md`

# Chatbot Query Flow Documentation

This document explains the step-by-step lifecycle of a query—from the moment the user types it in the terminal to when the final answer is printed—for both versions of the chatbot (`chatbot_module` and `chatbot_module_v2`). It also defines the roles of the specific agents and services involved.

---

## 1. `chatbot_module` (Legacy Architecture)

The original module uses an LLM-first or monolithic agent architecture, where a central agent manages the entire process.

### **Query Lifecycle**
1. **Terminal Input:** User runs `python main.py`, triggering the `run()` loop in `chatbot.py`. User types a query.
2. **Agent Delegation:** `chatbot.py` sends the query to the core `ProductPortfolioAgent` (`product_portfolio_agent.py`).
3. **Intent & Retrieval:** The agent passes the query to the `search_pipeline.py` to fetch relevant information.
4. **Data Sourcing:** The search pipeline queries databases:
   - `graph_service.py`: Fetches relational data from Neo4j.
   - `knowledge_base.py`: Fetches tabular data from SQLite.
5. **Specialized Engines (if applicable):**
   - If the query is a comparison, it uses `comparative_engine.py`.
   - If the query is asking for recommendations, it uses `recommendation_engine.py`.
6. **LLM Formatting:** The retrieved data and the original query are passed to `llm_formatter.py`.
7. **Terminal Output:** The LLM generates a natural language response, and `chatbot.py` prints the formatted answer to the terminal.

### **Agents & Services Defined**
- **`ProductPortfolioAgent`**: The "brain" or orchestrator of the legacy system. Decides which services to call.
- **`Search Pipeline`**: Aggregates data from Neo4j and SQLite.
- **`Comparative Engine`**: Handles logic for "compare X and Y" queries.
- **`Recommendation Engine`**: Handles logic for "best vehicle for Z" queries.
- **`LLM Formatter`**: Takes raw database JSON and turns it into readable conversational text using an LLM.

---

## 2. `chatbot_module_v2` (Retrieval-First Modular Architecture)

The V2 module is a professional-grade, retrieval-first architecture. It strictly controls execution flow, validates data *before* invoking an LLM, and utilizes a robust LLM Manager to handle rate limits and fallbacks.

### **Query Lifecycle**
1. **Terminal Input:** User runs `python app/main.py`. The input is captured by `app/main.py` and passed to `app/orchestrator.py`.
2. **Pipeline Execution:** The orchestrator invokes `pipelines/rag_pipeline.py` (or a specific retrieval pipeline).
3. **Classification & Extraction:**
   - `services/intent_classifier.py` determines the query intent (e.g., comparison, listing, specification).
   - `services/entity_extractor.py` extracts canonical entities (e.g., mapping "tata cv" -> "TATA MOTORS COMMERCIAL VEHICLES").
4. **Query Routing & Fast-Tracking:**
   - `services/query_router.py` analyzes the intent.
   - *LLM Bypass:* If the query is a direct data lookup (like a product list), the router fetches data directly from the databases and skips the LLM generation entirely, instantly returning the structured result.
5. **Data Sourcing (Agents):** If not bypassed, specific retrieval agents gather data:
   - `agents/retrieval_agent.py` pulls documents from SQL/Vector stores.
   - `agents/kg_agent.py` pulls relations from `services/neo4j_service.py` and exact structures from `services/json_kg_service.py`.
6. **Validation & Filtering:**
   - `services/context_deduplicator.py` and `services/context_ranker.py` clean up the raw data.
   - `services/fact_validator.py` ensures the data strictly answers the user's query without hallucination.
7. **LLM Generation with Fallbacks:**
   - The cleaned data is sent to `agents/formatter_agent.py`.
   - The formatter uses `services/llm_manager.py`. It first tries **Gemini**. If Gemini fails (rate limits, network), it silently falls back to **Groq**.
8. **Terminal Output:** The generated response (or the bypassed structured data) is returned to the orchestrator and printed to the terminal. Error traces are hidden and saved to `logs/error.log` via the custom `app/logger.py`.

### **Agents & Services Defined**
- **`Orchestrator`**: Coordinates the multi-step pipelines.
- **`Intent Classifier & Entity Extractor`**: Pre-processing natural language into structured actions and normalized names.
- **`Query Router`**: Decides whether to use an LLM or bypass it completely for raw data queries.
- **`Retrieval Agent & KG Agent`**: Specialized workers that talk to Neo4j, SQLite, and JSON Knowledge Graphs.
- **`Context Ranker / Deduplicator / Fact Validator`**: A suite of services that act as a strict firewall to prevent LLM hallucinations by ensuring context is clean and factual.
- **`Formatter Agent`**: The final worker that drafts the natural language response.
- **`LLM Manager`**: A resilient wrapper managing API limits, keys, and multi-provider fallbacks (Gemini → Groq).
- **`JSON / Neo4j Services`**: The actual database interfaces handling connections, fuzzy matching, and exponential backoff.
