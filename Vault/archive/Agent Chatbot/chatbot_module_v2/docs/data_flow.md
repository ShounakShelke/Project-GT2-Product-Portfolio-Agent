# data_flow.md

**Path:** `archive\Agent Chatbot\chatbot_module_v2\docs\data_flow.md`

# Data Flow

1. User submits query to `FastAPI` (/chat).
2. `AgentOrchestrator` receives the query and checks `Memory Cache`.
3. If not cached, `QueryPlanner` plans the strategy.
4. `RetrievalPipeline` executes parallel agents:
   - `KGAgent` queries JSON KG and Neo4j.
   - `RetrievalAgent` queries SQLite and Vector DB.
   - `ResearchAgent` scrapes if needed.
5. `ValidationAgent` ensures info correctness.
6. `PortfolioAgent` applies business rules.
7. `FormatterAgent` prepares the final text.
8. Cache is updated.
9. Response is returned to User.
