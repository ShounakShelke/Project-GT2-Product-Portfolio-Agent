# DRAF Changelog Summary

Date: 2026-06-15

## Latest Phase-4/5 Quality & Procurement Update

- **16-Stage Orchestrated Research Pipeline** (`research_agent.py`): Replaced request-time summaries with a full systematic agent workflow (classification, planning, discovery, extraction, validation, conflict resolution, persistence, and multidimensional analysis).
- **Planner & Intent Facets** (`planner.py`): Integrated intent faceting (procurement, comparison, market intelligence, fleet planning, portfolio) to output tailored section contracts and fields.
- **Recovery & Weight Engines** (`recovery.py`, `gvw_recovery.py`): Orchestrated recovery engines to mathematically derive payload, check price structures, and recover GVW/GCW/GTW via live API and model databases.
- **Informatics Scoring & Decisioning** (`procurement_analysis.py`, `decision.py`, `competitive_analysis.py`): Re-engineered operational, commercial, risk, and scalability scoring models, integrated SWOT points, and added a battery-only safeguard to prevent blind EV recommendations.
- **Registry & Knowledge Graph Expansion** (`knowledge_graph.py`): Extended relationship nodes (`owns`, `manufactures`, `supports`, `used_for`) to support retrieval assembly.
- **Upcoming Model Filtering** (`upcoming_model.py`): Improved candidates filtering to reject parent OEM names.

## Phase 9 & 10: Dynamic Intelligence & Output Formatting
- **LLM Context Wiring** (`live_research.py`): Passed previously siloed competitive, procurement, and decision data directly into the LLM system prompt.
- **Dynamic Response Style Engine** (`response_style.py`): Added Stage 11.5 to classify query intents into 10 response styles (e.g., FACT_QUERY, PROCUREMENT_QUERY). Removed the rigid 6-section template restriction in favor of query-adaptive markdown formats.
- **Consultant Persona Integration**: Upgraded the Groq prompt to operate as a combined McKinsey Fleet Consultant, Procurement Analyst, and CV Strategist.

## Verification Note

All 50 unit and integration tests executed cleanly: 49 passed, 1 skipped. Fast compilation checks and test executions have been automated.
