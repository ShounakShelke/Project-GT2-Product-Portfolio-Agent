# API_Documentation.md

**Path:** `docs\API_Documentation.md`

# API Documentation

The FastAPI backend exposes the following key routes:

## GraphRAG Routes (`/graph`)
- `GET /graph/health`: Returns Neo4j connectivity status.
- `GET /graph/summary`: Returns counts of Nodes, Products, Brands, OEMs.
- `GET /graph/search?q={query}`: Searches for exact or fuzzy node matches.
- `GET /graph/neighborhood?entity={name}&depth=2`: Gets neighboring nodes and relationships.
- `POST /graph/sync`: Synchronizes JSON/SQL data into Neo4j via idempotent merges.

## Chat Routes
- `POST /chat/completions`: Main interaction endpoint for conversational agent.

## Admin/Testing Routes
- `POST /admin/testing-docx`: Generates simulated testing `.docx` files.
