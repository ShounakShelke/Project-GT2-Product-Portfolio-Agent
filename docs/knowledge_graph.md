# Knowledge Graph

DRAF builds graph context from validated product records during the query pipeline and ingestion runner.

## Entity Types

- OEM
- Vehicle
- Battery
- Powertrain
- Range
- Charging System
- Payload
- Market Segment
- Use Case

## Relationships

| Relationship | Meaning |
|---|---|
| `OEM owns Vehicle` | Manufacturer-to-product ownership. |
| `Vehicle uses Battery` | Battery capacity/configuration evidence. |
| `Vehicle uses Powertrain` | Driveline or powertrain evidence. |
| `Vehicle uses Charging System` | Charging capability evidence. |
| `Vehicle supports Use Case` | Operational use-case evidence. |
| `Vehicle belongs_to Market Segment` | Portfolio/category classification. |
| `Vehicle has Range/Payload` | Range and payload evidence when available. |

## Current Implementation

Path:

```text
backend/app/services/knowledge_graph.py
```

The graph is built in memory from validated products and used by `HybridRetrievalService` to create graph retrieval hits.

## Current Evidence Coverage

- Volvo, Scania, and Tata create graph entities from verified seed products.
- Ashok Leyland creates graph entities from official evidence-derived product families such as trucks, buses, LCVs, Boss 1218 Electric, and AVTR 55T Electric Tractor.
- Daimler India/BharatBenz creates graph entities from official evidence-derived families such as MDT, HDT R, HDT RT, HDT C, HDT T, and bus portfolio.

## Future Persistence

Database models already exist for:

```text
knowledge_entities
knowledge_relationships
```

The next deep-ingestion phase should persist graph updates from the ingestion runner instead of only building graph context during query-time execution.
