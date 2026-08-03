# Improvement Report
**Generated:** 2026-07-06T13:12:28.830363+00:00

## Issues Detected

### Low Retrieval Quality
The following queries returned insufficient keyword coverage:

- **BQ-01** `What is the payload capacity of Altigreen neEV?` — coverage: 0% | missing: ['payload', 'kg', 'altigreen', 'neev']
- **BQ-02** `Compare Tata Ace Gold vs Mahindra Treo Zor for last-mile del` — coverage: 0% | missing: ['comparison', 'payload', 'tata', 'mahindra']
- **BQ-03** `Which electric commercial vehicle has the highest range unde` — coverage: 0% | missing: ['range', 'km', 'electric', 'payload']
- **BQ-04** `What are the battery capacity and motor specifications of th` — coverage: 0% | missing: ['battery', 'kwh', 'motor', 'switch']
- **BQ-05** `Recommend a vehicle for cold chain logistics with 2 tonne pa` — coverage: 0% | missing: ['recommend', 'payload', 'range', 'cold chain']

**Recommended Fix:** Expand entity_aliases.json and SPEC_KEYS in FactExtractionAgent.

### High Latency Queries

- **BQ-01** `What is the payload capacity of Altigreen neEV?` — 74666.4ms
- **BQ-03** `Which electric commercial vehicle has the highest range unde` — 62476.3ms
- **BQ-04** `What are the battery capacity and motor specifications of th` — 158184.6ms
- **BQ-05** `Recommend a vehicle for cold chain logistics with 2 tonne pa` — 67278.5ms

**Recommended Fix:** Cache warm-up for common queries at startup.

### Low Entity Extraction Accuracy

- **BQ-01** `What is the payload capacity of Altigreen neEV?` — accuracy: 0% | details: {'OEM': {'expected': ['ALTIGREEN'], 'extracted': [], 'hits': []}}
- **BQ-02** `Compare Tata Ace Gold vs Mahindra Treo Zor for last-mile del` — accuracy: 0% | details: {'OEM': {'expected': ['TATA', 'MAHINDRA'], 'extracted': [], 'hits': []}}
- **BQ-04** `What are the battery capacity and motor specifications of th` — accuracy: 0% | details: {'OEM': {'expected': ['SWITCH'], 'extracted': [], 'hits': []}}

**Recommended Fix:** Expand entity_aliases.json with more OEM names and vehicle aliases.


## Improvement Roadmap

| Priority | Area | Action |
|----------|------|--------|
| P1 | Knowledge Base | Run bootstrap loader to populate SQLite/Vector from JSON KG |
| P1 | Entity Extraction | Expand OEM/Vehicle aliases in entity_aliases.json |
| P2 | Website Discovery | Add more OEM domains to KNOWN_OEM_DOMAINS registry |
| P2 | Fact Extraction | Add more SPEC_KEYS and regex patterns |
| P3 | Neo4j | Enable Neo4j for graph relationship queries |
| P3 | Vector | Switch Qdrant to persistent mode for cross-session retention |
| P4 | Caching | Implement query cache warm-up from historical logs |