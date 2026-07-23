# architecture.md

**Path:** `archive\Agent Chatbot\chatbot_module_v2\docs\architecture.md`

# Architecture Documentation

The system follows a parallel multi-agent retrieval architecture.

## Flow
1. **Presentation Layer:** React Frontend (External)
2. **API Layer:** FastAPI Backend exposing endpoints.
3. **Central Orchestrator:** Manages the pipeline.
4. **Query Planner:** Determines search intent and target DBs.
5. **Parallel Retrieval Agents:**
   - `ResearchAgent`: Web Crawling, Scraper.
   - `KGAgent`: JSON KG and Neo4j.
   - `RetrievalAgent`: SQLite and Vector DB.
6. **Context Aggregator:** Combines results.
7. **Validation:** Validates information correctness.
8. **Reasoning:** Applies business logic.
9. **Portfolio Agent:** Specific product checks.
10. **Formatter:** Generates final report response.
