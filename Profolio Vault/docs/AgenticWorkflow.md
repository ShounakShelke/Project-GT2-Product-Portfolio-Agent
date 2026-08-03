# AgenticWorkflow.md

**Path:** `docs\AgenticWorkflow.md`

# Agentic Workflow

In Phase 2, the agentic workflow involves:
1. **Chatbot First Experience**: The primary interface for research is conversational.
2. **Neo4j Graph Queries**: The agent converts natural language queries to Cypher queries and executes them against the local Neo4j desktop instance at `neo4j://127.0.0.1:7687`.
3. **GraphRAG**: Extracted intelligence is used to navigate the relationships between OEMs, Products, and Variants.
4. **Automated Documentation**: Agents generate comparison reports directly into `.docx` format using `/admin/testing-docx` and similar pipelines.
