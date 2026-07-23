# Neo4j_Guide.md

**Path:** `docs\Neo4j_Guide.md`

# Neo4j Guide

## Local Setup
1. Download and install Neo4j Desktop.
2. Create a local DBMS named `productdetails`.
3. Set the password to `abcde12345`.
4. Start the database.

## Schema
- `Product`: Main product nodes.
- `OEM`: Original Equipment Manufacturers.
- `Brand`: Product brands.
- `Variant`: Trims and variants of a product.
- Relationships: `MANUFACTURES`, `HAS_BRAND`, `HAS_VARIANT`, `COMPETES_WITH`.

## Syncing
Trigger a sync from SQLite to Neo4j using:
`POST http://localhost:8000/graph/sync`
