# Agent Architecture

DRAF uses a staged agent workflow:

- Query Router
- Research Planner
- Discovery Agent
- Reader Agent
- PDF Agent
- Extraction Agent
- Validation Agent
- Knowledge Agent
- Comparison Agent
- Recommendation Agent
- Report Agent
- Trust Agent

The current implementation runs these stages in `ResearchAgent`; comparison and recommendation behavior lives inside the report synthesis layer and can be split into dedicated agents later without changing the API contract.
