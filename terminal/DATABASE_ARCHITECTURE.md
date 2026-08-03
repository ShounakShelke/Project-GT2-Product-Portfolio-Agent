# 🗄️ Database Architecture: Multi-DB Hybrid Strategy (v1.5)

## 📌 Overview
The platform rejects the "one-size-fits-all" database approach. Instead, it employs a **Polyglot Persistence** strategy, using four distinct database technologies to handle different types of data and retrieval patterns. This ensures that technical specifications are 100% accurate while portfolio structures remain flexible.

---

## 🗺️ Database Ecosystem Map

```mermaid
graph TD
    Query[User Query] --> Router[Query Router]
    
    Router -->|Hierarchy/Structure| JSON[JSON Knowledge Graph]
    Router -->|Relationships/Links| NEO[Neo4j Graph DB]
    Router -->|Technical Specs| SQL[SQLite DB]
    Router -->|Semantic/Application| VEC[Vector Store]
    
    JSON --> Agg[Context Aggregator]
    NEO --> Agg
    SQL --> Agg
    VEC --> Agg
    
    Agg --> LLM[LLM Generation]
```

---

## 🛠️ Detailed Database Specifications

### 1. JSON Knowledge Graph (The Skeleton)
**Purpose**: Stores the primary product hierarchy of the OEM.
- **Storage Strategy**: Document-based JSON files.
- **Schema**: `OEM` $\rightarrow$ `Category` $\rightarrow$ `Product` $\rightarrow$ `Basic Info`.
- **When Used**: 
    - Portfolio queries (`portfolio_query`).
    - Validating if a vehicle exists within an OEM's range.
- **When NOT Used**: For precise technical specs or complex relationship queries.

### 2. Neo4j Graph Database (The Connective Tissue)
**Purpose**: Maps complex relationships between OEMs, Vehicles, and Market Segments.
- **Storage Strategy**: Labeled Property Graph (LPG).
- **Schema**: 
    - **Nodes**: `OEM`, `Vehicle`, `Category`, `Specification`, `Market`.
    - **Edges**: `MANUFACTURES`, `BELONGS_TO`, `COMPETES_WITH`, `HAS_SPEC`.
- **When Used**: 
    - Cross-OEM comparisons (`product_comparison`).
    - Finding similar vehicles across different brands.
    - Market mapping.
- **When NOT Used**: For simple key-value lookups.

### 3. SQLite (The Fact Sheet)
**Purpose**: High-precision storage for technical specifications.
- **Storage Strategy**: Relational SQL tables.
- **Schema**: 
    - `Vehicles`: `id`, `name`, `oem_id`, `model_year`.
    - `Specifications`: `vehicle_id`, `spec_name` (e.g., Payload), `spec_value` (e.g., 600kg), `unit`.
- **When Used**: 
    - Specification queries (`specification_query`).
    - Technical fact-sheet generation.
- **When NOT Used**: For hierarchical navigation or semantic search.

### 4. Vector Store (The Semantic Bridge)
**Purpose**: Handles unstructured data and semantic similarity.
- **Storage Strategy**: High-dimensional embeddings (FAISS/Chroma).
- **Schema**: `Vector` $\rightarrow$ `Metadata (Source, Text, Vehicle)`.
- **When Used**: 
    - Application-based queries (`application_query`).
    - "Find vehicles similar to X" queries.
    - Searching through crawled web data.
- **When NOT Used**: When 100% factual precision is required (use SQLite instead).

---

## 🔄 Data Synchronization & Flow

### The Retrieval Priority Chain
When a query is routed, the system follows this priority to minimize latency:
1. **JSON KG** $\rightarrow$ Fast check for existence and hierarchy.
2. **SQLite** $\rightarrow$ Fetch exact technical values.
3. **Neo4j** $\rightarrow$ Resolve relationships and competitors.
4. **Vector DB** $\rightarrow$ Find semantic matches for applications.
5. **Deep Research** $\rightarrow$ Trigger web crawler if the above return null or low confidence.

### Storage Strategy Summary

| Feature | JSON KG | Neo4j | SQLite | Vector DB |
| :--- | :--- | :--- | :--- | :--- |
| **Data Type** | Hierarchical | Relational/Graph | Tabular | Embeddings |
| **Query Speed** | Ultra Fast | Fast | Fast | Medium |
| **Precision** | High (Structure) | High (Links) | Absolute (Specs) | Probabilistic |
| **Flexibility** | High | Very High | Low | High |
| **Primary Role** | Skeleton | Connectivity | Fact Sheet | Discovery |

---

## 🛡️ Integrity & Consistency
To prevent data drift, the platform uses a **Single Source of Truth (SSOT)** approach:
- The `populate_kb.py` script acts as the master orchestrator, ensuring that a vehicle added to the JSON KG is also indexed in SQLite and Neo4j.
- Entity Aliases (`entity_aliases.json`) ensure that "Ace EV" and "Tata Ace Electric" map to the same unique ID across all four databases.