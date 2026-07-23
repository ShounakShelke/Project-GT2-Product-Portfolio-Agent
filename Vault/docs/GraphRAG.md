# GraphRAG.md

**Path:** `docs\GraphRAG.md`

# GraphRAG System

GraphRAG (Graph Retrieval-Augmented Generation) uses the Neo4j database to feed context into LLM responses.

## Retrieval Process
1. User asks a question (e.g., "Compare Tata Motors and Volvo trucks").
2. The agent identifies entities: `Tata Motors`, `Volvo`.
3. Queries are dispatched to `/graph/neighborhood` to fetch node relationships.
4. The exact schema structure is converted to natural text summaries.
5. The LLM consumes the summaries to construct the final response.
