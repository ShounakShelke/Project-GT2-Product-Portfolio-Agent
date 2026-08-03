# DATABASE_SCHEMA.md

**Path:** `docs\DATABASE_SCHEMA.md`

# Profolio — Database Schema Reference

> **Last Updated:** 2026-07-20

---

## Overview

Profolio uses a **two-database strategy**:
- **SQLite** (`draf_local.db`) — Knowledge cache: raw crawl data, extracted facts, product registry, vector embeddings, review queue, ingestion history
- **Neo4j** — Knowledge Graph: canonical entities (OEM, Product, Category), relationships, graph-traversal queries

SQLite is always required. Neo4j is optional — the system degrades gracefully when unavailable.

---

## SQLite Schema

```mermaid
erDiagram
    SOURCES {
        TEXT id PK
        TEXT url
        TEXT source_type
        TEXT manufacturer
        TEXT raw_html
        TEXT raw_text
        TEXT content_hash
        TEXT crawl_timestamp
        TEXT last_modified
    }

    EXTRACTED_PRODUCTS {
        TEXT id PK
        TEXT manufacturer
        TEXT product_name
        TEXT category
        TEXT vehicle_type
        TEXT source_url FK
        TEXT attributes_json
        INT confidence_score
        TEXT extraction_timestamp
    }

    PRODUCT_REGISTRY {
        TEXT id PK
        TEXT manufacturer
        TEXT product_name
        TEXT canonical_name
        TEXT category
        TEXT normalized_category
        TEXT status
        TEXT last_updated
    }

    KNOWLEDGE_ITEMS {
        TEXT id PK
        TEXT item_type
        TEXT content
        TEXT source_url
        TEXT embedding_json
        TEXT created_at
    }

    INGESTION_JOBS {
        TEXT id PK
        TEXT oem
        TEXT cadence
        TEXT status
        INT sources_discovered
        INT sources_processed
        INT products_extracted
        INT failed_extractions
        TEXT created_at
        TEXT completed_at
    }

    REVIEW_QUEUE {
        TEXT id PK
        TEXT product_id FK
        TEXT review_type
        TEXT field_name
        TEXT proposed_value
        TEXT reason
        TEXT status
        TEXT decision_value
        TEXT created_at
    }

    PORTFOLIO_SNAPSHOTS {
        TEXT id PK
        TEXT oem
        TEXT report_json
        TEXT generated_at
    }

    VECTOR_UNITS {
        TEXT id PK
        TEXT source_url
        TEXT chunk_text
        TEXT embedding_json
        TEXT created_at
    }

    RESEARCH_SESSIONS {
        TEXT id PK
        TEXT query
        TEXT status
        TEXT report_json
        TEXT created_at
    }

    SOURCES ||--o{ EXTRACTED_PRODUCTS : "extracted from"
    PRODUCT_REGISTRY ||--o{ REVIEW_QUEUE : "has reviews"
    SOURCES ||--o{ VECTOR_UNITS : "chunked into"
    SOURCES ||--o{ KNOWLEDGE_ITEMS : "produces"
```

---

## Table Descriptions

### `sources`
Stores every crawled web page or PDF. The `content_hash` enables change detection — only pages that have changed since last crawl are re-processed.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT (UUID) | Primary key |
| `url` | TEXT | Source URL (unique per manufacturer) |
| `source_type` | TEXT | `web` or `pdf` |
| `manufacturer` | TEXT | OEM name |
| `raw_html` | TEXT | Raw HTML content |
| `raw_text` | TEXT | Cleaned text for extraction |
| `content_hash` | TEXT | SHA256 hash for change detection |
| `crawl_timestamp` | TEXT | ISO8601 timestamp |
| `last_modified` | TEXT | HTTP Last-Modified header |

---

### `extracted_products`
Stores structured product facts extracted by `ExtractionAgent`. `attributes_json` contains the full `FactValue` dict (value, source, evidence_weight, confidence, recovery_method, etc.).

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT | Primary key |
| `manufacturer` | TEXT | OEM name |
| `product_name` | TEXT | Product name as extracted |
| `category` | TEXT | Normalized category |
| `vehicle_type` | TEXT | `truck`, `bus`, `lcv`, etc. |
| `source_url` | TEXT | FK to sources |
| `attributes_json` | TEXT | JSON blob of all facts |
| `confidence_score` | INT | 0–100 |
| `extraction_timestamp` | TEXT | When extracted |

---

### `product_registry`
The canonical product store — deduplicated, normalized, and validated. This is the source of truth for portfolio generation.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT | Primary key |
| `manufacturer` | TEXT | OEM name |
| `product_name` | TEXT | Raw name |
| `canonical_name` | TEXT | Deduplicated canonical name |
| `category` | TEXT | Raw category |
| `normalized_category` | TEXT | Taxonomy-normalized category |
| `status` | TEXT | `active`, `archived`, `pending_review` |
| `last_updated` | TEXT | Last update timestamp |

---

### `review_queue`
Human-in-the-loop review queue. When the system detects conflicting data or low-confidence extractions, it creates review items.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT | Primary key |
| `product_id` | TEXT | FK to product_registry |
| `review_type` | TEXT | `field_conflict`, `low_confidence`, `new_product` |
| `field_name` | TEXT | Which field needs review |
| `proposed_value` | TEXT | System's proposed value |
| `reason` | TEXT | Why flagged |
| `status` | TEXT | `pending`, `approved`, `rejected`, `modified` |
| `decision_value` | TEXT | Human-decided value |
| `created_at` | TEXT | Timestamp |

---

### `ingestion_jobs`
Audit log of all ingestion pipeline runs.

---

### `knowledge_items`
Semantic chunks for vector retrieval. Each item has a `embedding_json` field containing the sentence-transformer embedding vector.

---

### `vector_units`
Vector retrieval units — chunked text from sources with embeddings for similarity search.

---

### `research_sessions`
Saved research sessions. `researchId` in `AgentReport` maps to `id` here.

---

### `portfolio_snapshots`
Cached portfolio reports. Enables instant re-retrieval without re-running the full pipeline.

---

## Neo4j Schema

### Node Labels

| Label | Properties | Description |
|-------|-----------|-------------|
| `OEM` | `name`, `country`, `founded`, `hq`, `website` | Manufacturer entity |
| `Product` | `name`, `manufacturer`, `category`, `powertrain`, `gvw`, `payload`, `price`, `range`, `power`, `torque`, `engine`, `transmission`, `cabin` | Vehicle product |
| `Category` | `name`, `code`, `parent` | Vehicle category in taxonomy |
| `Application` | `name`, `industry` | Use case / application area |
| `Feature` | `name`, `type` | Product feature (safety, connectivity, etc.) |

### Relationship Types

| Relationship | From | To | Properties | Description |
|-------------|------|----|-----------|-------------|
| `MAKES` | OEM | Product | (none) | OEM manufactures product |
| `COMPETES_WITH` | OEM | OEM | `segment` | OEM competition |
| `COMPETES_WITH` | Product | Product | `segment`, `score` | Product competition |
| `BELONGS_TO` | Product | Category | `confidence` | Product categorization |
| `USED_FOR` | Product | Application | `confidence` | Application domain |
| `HAS_FEATURE` | Product | Feature | `value` | Product feature |
| `PARENT_OF` | Category | Category | (none) | Category hierarchy |

### Graph Schema Diagram

```mermaid
graph LR
    OEM["OEM\n(Tata Motors CV)"] -->|MAKES| P1["Product\n(Signa 5530.S)"]
    OEM -->|MAKES| P2["Product\n(Prima 4928.S)"]
    OEM2["OEM\n(Ashok Leyland)"] -->|MAKES| P3["Product\n(AVTR 5530)"]
    OEM -->|COMPETES_WITH| OEM2
    P1 -->|COMPETES_WITH| P3
    P1 -->|BELONGS_TO| CAT["Category\n(Heavy Duty Truck)"]
    P1 -->|USED_FOR| APP["Application\n(Long Haul Logistics)"]
    P1 -->|HAS_FEATURE| FEAT["Feature\n(BS6 Phase 2 Engine)"]
    CAT2["Category\n(Commercial Vehicle)"] -->|PARENT_OF| CAT
```

---

## Example Cypher Queries

```cypher
-- 1. All OEMs
MATCH (o:OEM) RETURN o.name AS name, o.country AS country LIMIT 30;

-- 2. All products for Tata Motors
MATCH (o:OEM {name: "Tata Motors CV"})-[:MAKES]->(p:Product)
RETURN p.name, p.category, p.gvw, p.payload ORDER BY p.category;

-- 3. Competitive landscape for heavy trucks
MATCH (p:Product)-[:BELONGS_TO]->(c:Category {name: "Heavy Duty Truck"})
RETURN p.name, p.manufacturer, p.gvw, p.payload ORDER BY p.manufacturer;

-- 4. Product neighborhood (2-hop)
MATCH path = (p:Product {name: "Tata Signa 5530.S"})-[*1..2]-(n)
RETURN path LIMIT 50;

-- 5. Products competing with a specific product
MATCH (p:Product {name: "Tata Prima 4928.S"})-[:COMPETES_WITH]->(c:Product)
RETURN c.name, c.manufacturer, c.gvw, c.payload;

-- 6. Node count by label
MATCH (n) RETURN labels(n)[0] AS label, count(n) AS count ORDER BY count DESC;

-- 7. OEMs with most products
MATCH (o:OEM)-[:MAKES]->(p:Product)
RETURN o.name AS oem, count(p) AS product_count ORDER BY product_count DESC;

-- 8. Products by powertrain
MATCH (p:Product)
RETURN p.powertrain AS powertrain, count(p) AS count ORDER BY count DESC;

-- 9. All electric vehicles
MATCH (p:Product) WHERE toLower(p.powertrain) CONTAINS "electric"
RETURN p.name, p.manufacturer, p.range, p.battery;

-- 10. Category hierarchy
MATCH (parent:Category)-[:PARENT_OF]->(child:Category)
RETURN parent.name AS parent, child.name AS child ORDER BY parent.name;

-- 11. Full text search on product names
MATCH (n)
WHERE toLower(n.name) CONTAINS toLower("signa")
RETURN n LIMIT 20;

-- 12. OEM relationship types count
MATCH ()-[r]->() RETURN type(r) AS relationship, count(r) AS count ORDER BY count DESC;
```

---

## Example SQL Queries

```sql
-- 1. Products with highest confidence score
SELECT manufacturer, product_name, category, confidence_score
FROM product_registry
ORDER BY confidence_score DESC
LIMIT 20;

-- 2. Recent ingestion jobs
SELECT oem, status, sources_processed, products_extracted, created_at
FROM ingestion_jobs
ORDER BY created_at DESC
LIMIT 10;

-- 3. Pending review items
SELECT r.field_name, r.proposed_value, r.reason, p.manufacturer, p.product_name
FROM review_queue r
JOIN product_registry p ON r.product_id = p.id
WHERE r.status = 'pending';

-- 4. Source coverage by OEM
SELECT manufacturer, count(*) AS source_count
FROM sources
GROUP BY manufacturer
ORDER BY source_count DESC;

-- 5. Research session history
SELECT id, query, status, created_at
FROM research_sessions
ORDER BY created_at DESC
LIMIT 20;
```

---

## Database Indexes

### SQLite (recommended)
```sql
CREATE INDEX IF NOT EXISTS idx_sources_manufacturer ON sources(manufacturer);
CREATE INDEX IF NOT EXISTS idx_sources_url ON sources(url);
CREATE INDEX IF NOT EXISTS idx_products_manufacturer ON extracted_products(manufacturer);
CREATE INDEX IF NOT EXISTS idx_registry_manufacturer ON product_registry(manufacturer);
CREATE INDEX IF NOT EXISTS idx_registry_status ON product_registry(status);
CREATE INDEX IF NOT EXISTS idx_review_status ON review_queue(status);
CREATE INDEX IF NOT EXISTS idx_jobs_oem ON ingestion_jobs(oem);
CREATE INDEX IF NOT EXISTS idx_jobs_created ON ingestion_jobs(created_at);
```

### Neo4j (recommended)
```cypher
CREATE INDEX oem_name FOR (o:OEM) ON (o.name);
CREATE INDEX product_name FOR (p:Product) ON (p.name);
CREATE INDEX product_manufacturer FOR (p:Product) ON (p.manufacturer);
CREATE INDEX category_name FOR (c:Category) ON (c.name);
```

---

## Migration Strategy (Alembic)

```bash
# Create a new migration
cd apps/backend
uv run alembic revision --autogenerate -m "add feature_x"

# Apply migrations
uv run alembic upgrade head

# Rollback one step
uv run alembic downgrade -1
```

Config: `apps/backend/alembic.ini` + `apps/backend/alembic/` directory.

---

## Backup Strategy

### SQLite
```bash
# Simple file copy (offline backup)
cp apps/backend/draf_local.db backup/draf_local_$(date +%Y%m%d).db

# Online backup using SQLite API
sqlite3 apps/backend/draf_local.db ".backup backup/draf_local_online.db"
```

### Neo4j
```bash
# Neo4j dump (requires Neo4j to be stopped or use online backup)
neo4j-admin database dump --database=neo4j --to-path=./backup/

# Restore
neo4j-admin database load --database=neo4j --from-path=./backup/ --overwrite-destination=true
```

---

## Optimization Notes

1. **Vector embeddings** are stored as JSON in SQLite — consider migrating to a proper vector DB (Qdrant, Pinecone) for >100k documents
2. **Neo4j connection pool** is set to 50 — tune for your hardware (`NEO4J_MAX_CONNECTION_POOL_SIZE`)
3. **Graph query cache TTL** is 300 seconds — increase for read-heavy production workloads
4. **SQLite WAL mode** is recommended for concurrent access: `PRAGMA journal_mode=WAL;`
5. **Batch extraction** (Tier 5 Gemini) reduces API overhead significantly for missing fields
