# Knowledge Graph Architecture

The Knowledge Graph is the deterministic core of the intelligence platform, hosted on Neo4j.

## Ontological Schema

### Nodes
- **OEM**: The manufacturer (e.g., Tata Motors, Ashok Leyland).
- **Vehicle**: The specific model (e.g., Ace EV, Dost).
- **Category**: Vehicle class (e.g., SCV, LCV).
- **Market**: Geographic region.

### Relationships (Edges)
- `(OEM)-[:PRODUCES]->(Vehicle)`
- `(Vehicle)-[:BELONGS_TO]->(Category)`
- `(Vehicle)-[:COMPETES_WITH]->(Vehicle)`

## Flow & Updates
1. The **Fact Extraction Agent** outputs structured relationship triads.
2. The **Entity Normalizer** maps entities to canonical IDs (e.g., "TML" -> "Tata Motors").
3. The **Knowledge Graph Update Agent** performs `MERGE` operations on Neo4j to prevent duplicates.

## Advantages
- Ensures zero hallucination when determining competitor mappings.
- Instant multi-hop traversal (e.g., "Find all OEMs that produce SCVs that compete with Ace Gold").
