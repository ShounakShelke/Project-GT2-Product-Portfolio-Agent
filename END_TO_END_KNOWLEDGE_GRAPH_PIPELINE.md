# End-to-End Knowledge Graph Pipeline: From Webpage to Neo4j
**Comprehensive Technical Architecture Guide for Building a Production-Grade Knowledge Graph System**

---

## Section 16 — Real Project Folder Structure: Production-Grade Organization (Continued)

### Professional Project Structure (Continued)

```text
├── extractor/ # Information extraction module
│   ├── __init__.py
│   ├── rule_based.py
│   ├── llm_extractor.py
│   └── hybrid_extractor.py
│
├── entity_detector/ # Entity recognition module
│   ├── __init__.py
│   ├── company_detector.py
│   ├── vehicle_detector.py
│   ├── engine_detector.py
│   ├── feature_detector.py
│   └── category_detector.py
│
├── relationship_detector/ # Relationship extraction module
│   ├── __init__.py
│   ├── manufacturer_detector.py
│   ├── has_engine_detector.py
│   ├── runs_on_detector.py
│   ├── has_feature_detector.py
│   └── competes_with_detector.py
│
├── kg_builder/ # Knowledge graph construction module
│   ├── __init__.py
│   ├── json_schema.py
│   ├── node_builder.py
│   ├── relationship_builder.py
│   └── metadata_generator.py
│
├── validator/ # Data validation module
│   ├── __init__.py
│   ├── schema_validator.py
│   ├── business_rule_validator.py
│   ├── data_type_validator.py
│   ├── reference_validator.py
│   ├── confidence_validator.py
│   └── duplicate_detector.py
│
├── cypher_generator/ # Cypher generation module
│   ├── __init__.py
│   ├── node_generator.py
│   ├── relationship_generator.py
│   ├── parameter_builder.py
│   └── query_formatter.py
│
├── neo4j_loader/ # Neo4j database loader module
│   ├── __init__.py
│   ├── constraint_creator.py
│   ├── index_creator.py
│   ├── cypher_executor.py
│   └── transaction_manager.py
│
├── graph_queries/ # Business query module
│   ├── __init__.py
│   ├── vehicle_queries.py
│   ├── competitor_queries.py
│   ├── feature_queries.py
│   └── aggregation_queries.py
│
├── rag/ # Graph RAG module
│   ├── __init__.py
│   ├── query_generator.py
│   ├── context_builder.py
│   ├── llm_prompt_builder.py
│   └── answer_formatter.py
│
├── logs/ # Logging and monitoring
│   ├── scraper.log
│   ├── cleaner.log
│   ├── extractor.log
│   ├── validator.log
│   ├── cypher_generator.log
│   └── neo4j_loader.log
│
├── tests/ # Unit and integration tests
│   ├── test_scraper.py
│   ├── test_cleaner.py
│   ├── test_extractor.py
│   ├── test_entity_detector.py
│   ├── test_relationship_detector.py
│   ├── test_validator.py
│   ├── test_cypher_generator.py
│   └── test_neo4j_loader.py
│
├── scripts/ # Utility scripts
│   ├── run_pipeline.py
│   ├── validate_kg.py
│   ├── generate_docs.py
│   └── benchmark_performance.py
│
├── docs/ # Documentation
│   ├── architecture.md
│   ├── api_reference.md
│   └── deployment_guide.md
│
├── .env # Environment variables
├── .gitignore
├── README.md
├── requirements.txt
└── setup.py
```

### Folder Responsibilities

| Folder | Purpose | Key Files |
|--------|---------|-----------|
| **scraper/** | Extract raw HTML data from websites | base_scraper.py, beautiful_soup_scraper.py |
| **cleaner/** | Transform raw HTML into structured content | html_cleaner.py, text_normalizer.py |
| **extractor/** | Convert text to structured facts | rule_based.py, llm_extractor.py |
| **entity_detector/** | Identify entities for nodes | company_detector.py, vehicle_detector.py |
| **relationship_detector/** | Discover entity relationships | manufacturer_detector.py, has_engine_detector.py |
| **kg_builder/** | Construct Knowledge Graph JSON | json_schema.py, node_builder.py |
| **validator/** | Ensure data quality | schema_validator.py, business_rule_validator.py |
| **cypher_generator/** | Convert JSON to Cypher queries | node_generator.py, parameter_builder.py |
| **neo4j_loader/** | Load data into Neo4j | constraint_creator.py, cypher_executor.py |
| **graph_queries/** | Business-specific Cypher queries | vehicle_queries.py, competitor_queries.py |
| **rag/** | Graph RAG implementation | query_generator.py, context_builder.py |
| **logs/** | Monitoring and debugging | scraper.log, validator.log |

---

## Section 17 — Pipeline Summary: Final Visual Workflow

### Complete 17-Stage Pipeline Visualization

```mermaid
graph TD
    A[Website HTML] -->|1. Scraping| B[Raw JSON]
    B -->|2. Cleaning| C[Structured Content]
    C -->|3. Extraction| D[Facts Dictionary]
    D -->|4. Entity Detection| E[Entity List]
    E -->|5. Relationship Detection| F[Relationship Triples]
    F -->|6. KG Construction| G[Knowledge Graph JSON]
    G -->|7. Validation| H[Validated JSON]
    H -->|8. Cypher Generation| I[Cypher Script]
    I -->|9. Constraint Creation| J[Neo4j Constraints]
    J -->|10. Index Creation| K[Neo4j Indexes]
    K -->|11. Data Loading| L[Graph Database]
    L -->|12. Query Optimization| M[Indexed Graph]
    M -->|13. Business Queries| N[Query Results]
    N -->|14. Graph RAG| O[LLM Context]
    O -->|15. Prompt Construction| P[Enhanced Prompt]
    P -->|16. LLM Generation| Q[Final Answer]
    Q -->|17. User Delivery| R[End User]
```

### Text-Based Pipeline Summary

```text
┌───────────────────────────────────────────────────────────────────────────────┐
│ 1. WEBSITE SCRAPING                                                     │
│   Input:  Website URL (https://www.tatamotors.com/...)                  │
│   Output: Raw HTML JSON with metadata                                      │
│   Tool:   BeautifulSoup/Playwright/Scrapy                                │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 2. DATA CLEANING PIPELINE                                                │
│   Input:  Raw HTML JSON                                                  │
│   Output: Structured content JSON                                          │
│   Steps: HTML tag removal → Whitespace normalization → Duplicate removal →  │
│          Section splitting → Table extraction → Unit normalization         │
│   Tool:   Python regex + NLP                                             │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 3. INFORMATION EXTRACTION                                                │
│   Input:  Cleaned text content                                           │
│   Output: Structured facts dictionary                                      │
│   Methods: Rule-based extraction → LLM extraction → Hybrid approach        │
│   Tool:   Fine-tuned LLM or spaCy                                       │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 4. ENTITY DETECTION                                                      │
│   Input:  Extracted facts                                                │
│   Output: List of entity objects with IDs                                  │
│   Entity Types: Company, Vehicle, Engine, FuelType, Feature, Category      │
│   Tool:   Pattern matching + LLM reasoning                                │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 5. RELATIONSHIP DETECTION                                                │
│   Input:  Entities + Facts                                              │
│   Output: Relationship triples (source, target, type, properties)         │
│   Relationships: MANUFACTURES, HAS_ENGINE, RUNS_ON, HAS_FEATURE,     │
│                 BELONGS_TO, COMPETES_WITH                               │
│   Tool:   Pattern matching + LLM reasoning                                │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 6. KNOWLEDGE GRAPH JSON CONSTRUCTION                                     │
│   Input:  Nodes + Relationships                                          │
│   Output: Standardized Knowledge Graph JSON                                │
│   Schema: nodes[], relationships[], metadata{}                             │
│   Validation: JSON Schema + Business rules                               │
│   Tool:   Python dataclasses + jsonschema                                │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 7. JSON VALIDATION                                                        │
│   Input:  Knowledge Graph JSON                                            │
│   Output: Valid/invalid flag + error list                                 │
│   Checks: Schema validation → Business rules → Data types → References →   │
│           Confidence threshold → Duplicate detection                        │
│   Tool:   Python validation functions                                      │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 8. CYPHER GENERATION                                                      │
│   Input:  Validated Knowledge Graph JSON                                  │
│   Output: Complete Cypher script with parameters                           │
│   Rules: Each node → MERGE statement → Each relationship → MERGE        │
│   Tool:   Python template engine                                           │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 9. NEO4J CONSTRAINT CREATION                                              │
│   Input:  Cypher script                                                 │
│   Output: Neo4j database with constraints                                 │
│   Constraints: Unique IDs → Prevent duplicates                            │
│   Tool:   Cypher CREATE CONSTRAINT statements                            │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 10. NEO4J INDEX CREATION                                                  │
│   Input:  Graph schema                                                  │
│   Output: Optimized indexes for fast lookups                              │
│   Indexes: Label indexes → Property indexes → Full-text indexes            │
│   Tool:   Cypher CREATE INDEX statements                                 │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 11. NEO4J DATA LOADING                                                   │
│   Input:  Cypher script                                                 │
│   Output: Persistent graph database                                       │
│   Operations: Transaction execution → Node/relationship creation → Property  │
│               setting → Relationship linking                               │
│   Tool:   Neo4j Python driver                                           │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 12. GRAPH INDEXING                                                        │
│   Input:  Graph database                                                │
│   Output: Optimized query performance                                     │
│   Optimizations: Label compression → Property compression → Relationship    │
│                  chains → Memory mapping → Write-ahead logging             │
│   Tool:   Neo4j internal storage engine                                  │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 13. BUSINESS CYPHER QUERIES                                              │
│   Input:  Graph database                                                │
│   Output: Query results with business insights                             │
│   Examples: Find all Tata diesel pickups → Find competitors → Find       │
│             vehicles above 1500kg payload                                 │
│   Tool:   Cypher queries                                                │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 14. GRAPH RETRIEVAL                                                      │
│   Input:  Cypher query results                                           │
│   Output: Structured knowledge from graph                                  │
│   Method: Query execution → Result parsing → Context construction          │
│   Tool:   Neo4j driver                                                  │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 15. GRAPH RAG CONTEXT CONSTRUCTION                                       │
│   Input:  Retrieved graph data                                           │
│   Output: Enhanced LLM prompt with structured context                     │
│   Steps: Natural language question → Cypher generation → Graph retrieval →  │
│          Context construction                                            │
│   Tool:   Python prompt builder                                          │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 16. LLM PROMPT CONSTRUCTION                                              │
│   Input:  Graph RAG context                                             │
│   Output: Final prompt for LLM                                           │
│   Format: Instructions → Context → User question → Answer format           │
│   Tool:   LLM prompt engineering                                         │
└───────────────────────────────────────────────────────────────────────────────┘
                                ↓
┌───────────────────────────────────────────────────────────────────────────────┐
│ 17. LLM ANSWER GENERATION                                                 │
│   Input:  Enhanced prompt                                               │
│   Output: Natural language answer with citations                            │
│   Benefits: Structured retrieval → Relationship awareness → Reduced        │
│             hallucinations → Explainable answers                            │
│   Tool:   Large Language Model (Claude, GPT-4, etc.)                  │
└───────────────────────────────────────────────────────────────────────────────┘
```

---

## Appendix A: Complete Example Knowledge Graph JSON

### Full Knowledge Graph JSON for Tata Motors Intra V70

```json
{
  "nodes": [
    {
      "id": "company_tata_motors",
      "label": "Company",
      "properties": {
        "name": "Tata Motors",
        "type": "Company",
        "industry": "Automotive",
        "country": "India",
        "founded_year": 1945,
        "website": "https://www.tatamotors.com",
        "revenue_usd": 50000000000,
        "employees": 80000,
        "headquarters": "Mumbai, Maharashtra, India"
      },
      "aliases": ["Tata", "Tata Motors Limited", "TML"],
      "confidence": 0.98,
      "source": "extracted_from_text",
      "embedding_id": "emb_7f3a9c2b1e4d8f6a",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    },
    {
      "id": "vehicle_intra_v70",
      "label": "Vehicle",
      "properties": {
        "name": "Intra V70",
        "model": "V70",
        "series": "Intra",
        "type": "Pickup Truck",
        "payload_kg": 1700,
        "gvw_kg": 2990,
        "seating_capacity": 3,
        "wheelbase_mm": 2450,
        "launch_year": 2020,
        "body_type": "Pickup",
        "category": "Commercial Vehicle",
        "body_style": "Single Cab",
        "transmission_type": "Manual",
        "fuel_type": "Diesel",
        "engine_capacity_cc": 1497,
        "max_speed_kmh": 110,
        "fuel_tank_liters": 60,
        "length_mm": 4800,
        "width_mm": 1800,
        "height_mm": 1950,
        "ground_clearance_mm": 200,
        "cargo_volume_cubic_meters": 2.5,
        "towing_capacity_kg": 1500,
        "warranty_years": 3,
        "price_usd": 25000
      },
      "aliases": ["Tata Intra V70", "Intra V70 Pickup", "Tata V70"],
      "confidence": 0.95,
      "source": "extracted_from_text",
      "embedding_id": "emb_8e2b7d1f3c5a9b0",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    },
    {
      "id": "engine_diesel_1497cc",
      "label": "Engine",
      "properties": {
        "type": "Diesel",
        "capacity_cc": 1497,
        "fuel_type": "Diesel",
        "power_bhp": 70,
        "torque_nm": 140,
        "cylinder_count": 4,
        "valves_per_cylinder": 2,
        "compression_ratio": 17.5,
        "fuel_injection": "Common Rail",
        "turbocharger": true,
        "intercooler": true,
        "emission_standard": "BS6",
        "fuel_consumption_kmpl": 15.5,
        "co2_emissions_gperkm": 120
      },
      "aliases": ["1.5L Diesel", "1497 cc Diesel Engine", "Tata 1.5L Diesel"],
      "confidence": 0.92,
      "source": "extracted_from_text",
      "embedding_id": "emb_9f1c8e3a2b5d0c6e",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    },
    {
      "id": "fuel_type_diesel",
      "label": "FuelType",
      "properties": {
        "type": "Diesel",
        "energy_density_mj_per_kg": 43,
        "carbon_emissions_kg_per_km": 0.18,
        "sulfur_content_ppm": 10,
        "cetane_number": 51,
        "flash_point_celsius": 52,
        "auto_ignition_temperature_celsius": 256
      },
      "aliases": ["Diesel", "Diesel Fuel", "BS6 Diesel"],
      "confidence": 0.97,
      "source": "extracted_from_text",
      "embedding_id": "emb_a0b1c2d3e4f5a6b",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    },
    {
      "id": "transmission_5_speed_manual",
      "label": "Transmission",
      "properties": {
        "type": "Manual",
        "gears": 5,
        "gear_ratio_1st": 3.5,
        "gear_ratio_2nd": 2.1,
        "gear_ratio_3rd": 1.4,
        "gear_ratio_4th": 1.0,
        "gear_ratio_5th": 0.8,
        "final_drive_ratio": 4.1,
        "clutch_type": "Single Plate Dry Friction",
        "gear_shift_pattern": "H-pattern"
      },
      "aliases": ["5-speed Manual", "Manual Transmission", "MT"],
      "confidence": 0.94,
      "source": "extracted_from_text",
      "embedding_id": "emb_b1c2d3e4f5a6b7c",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    },
    {
      "id": "feature_dual_airbags",
      "label": "Feature",
      "properties": {
        "name": "Dual Airbags",
        "category": "Safety",
        "description": "Front dual airbag system for driver and passenger protection",
        "safety_rating": "4/5",
        "standard": "Mandatory for BS6 compliance"
      },
      "aliases": ["Dual Airbags", "Front Airbags", "SRS Airbags"],
      "confidence": 0.88,
      "source": "extracted_from_text",
      "embedding_id": "emb_c2d3e4f5a6b7c8d",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    },
    {
      "id": "feature_ergonomic_cabin",
      "label": "Feature",
      "properties": {
        "name": "Ergonomic Cabin",
        "category": "Comfort",
        "description": "Driver cabin designed for comfort and ease of use",
        "features": ["Adjustable steering", "Fabric seats", "Power windows"],
        "cabin_volume_cubic_meters": 2.8
      },
      "aliases": ["Ergonomic Cabin", "Comfortable Cabin", "Driver Compartment"],
      "confidence": 0.87,
      "source": "extracted_from_text",
      "embedding_id": "emb_d3e4f5a6b7c8d9e",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    },
    {
      "id": "category_pickup_truck",
      "label": "Category",
      "properties": {
        "type": "Pickup Truck",
        "segment": "Commercial Vehicles",
        "body_style": "Pickup",
        "market_position": "Urban Logistics",
        "payload_range_kg": "1500-2000",
        "use_case": "Last-mile delivery, urban logistics, small business"
      },
      "aliases": ["Pickup Truck", "Pickup", "Light Commercial Vehicle"],
      "confidence": 0.96,
      "source": "inferred_from_vehicle_type",
      "embedding_id": "emb_e4f5a6b7c8d9e0f",
      "created_at": "2024-07-21T15:30:00Z",
      "updated_at": "2024-07-21T15:30:00Z"
    }
  ],
  "relationships": [
    {
      "source": "company_tata_motors",
      "target": "vehicle_intra_v70",
      "type": "MANUFACTURES",
      "properties": {
        "since_year": 2020,
        "country": "India",
        "production_volume": 50000,
        "manufacturing_location": "Pune, Maharashtra",
        "export_markets": ["Southeast Asia", "Middle East", "Africa"]
      },
      "confidence": 0.98,
      "source": "extracted_from_text",
      "evidence": "Tata Motors manufactures Intra V70 pickup truck",
      "created_at": "2024-07-21T15:30:00Z"
    },
    {
      "source": "vehicle_intra_v70",
      "target": "engine_diesel_1497cc",
      "type": "HAS_ENGINE",
      "properties": {
        "engine_position": "Front",
        "drive_type": "RWD",
        "cooling_type": "Water Cooled",
        "fuel_system": "Common Rail Direct Injection",
        "emission_compliance": "BS6"
      },
      "confidence": 0.95,
      "source": "extracted_from_text",
      "evidence": "Intra V70 is powered by 1.5L diesel engine",
      "created_at": "2024-07-21T15:30:00Z"
    },
    {
      "source": "vehicle_intra_v70",
      "target": "fuel_type_diesel",
      "type": "RUNS_ON",
      "properties": {
        "fuel_type": "Diesel",
        "emission_standard": "BS6",
        "fuel_consumption_kmpl": 15.5
      },
      "confidence": 0.93,
      "source": "extracted_from_text",
      "evidence": "Vehicle runs on diesel fuel meeting BS6 standards",
      "created_at": "2024-07-21T15:30:00Z"
    },
    {
      "source": "vehicle_intra_v70",
      "target": "transmission_5_speed_manual",
      "type": "HAS_TRANSMISSION",
      "properties": {
        "transmission_type": "Manual",
        "gears": 5,
        "gear_shift_pattern": "H-pattern"
      },
      "confidence": 0.94,
      "source": "extracted_from_text",
      "evidence": "Intra V70 comes with 5-speed manual transmission",
      "created_at": "2024-07-21T15:30:00Z"
    },
    {
      "source": "vehicle_intra_v70",
      "target": "feature_dual_airbags",
      "type": "HAS_FEATURE",
      "properties": {
        "category": "Safety",
        "safety_rating": "4/5",
        "mandatory": true
      },
      "confidence": 0.88,
      "source": "extracted_from_text",
      "evidence": "Vehicle equipped with dual airbag safety feature",
      "created_at": "2024-07-21T15:30:00Z"
    },
    {
      "source": "vehicle_intra_v70",
      "target": "feature_ergonomic_cabin",
      "type": "HAS_FEATURE",
      "properties": {
        "category": "Comfort",
        "cabin_volume": 2.8
      },
      "confidence": 0.87,
      "source": "extracted_from_text",
      "evidence": "Vehicle features ergonomic cabin design",
      "created_at": "2024-07-21T15:30:00Z"
    },
    {
      "source": "vehicle_intra_v70",
      "target": "category_pickup_truck",
      "type": "BELONGS_TO",
      "properties": {
        "category_type": "Pickup Truck",
        "segment": "Commercial Vehicles"
      },
      "confidence": 0.96,
      "source": "inferred_from_vehicle_type",
      "evidence": "Intra V70 is classified as a pickup truck",
      "created_at": "2024-07-21T15:30:00Z"
    }
  ],
  "metadata": {
    "source_url": "https://www.tatamotors.com/commercial-vehicles/pickups/intra-v70/",
    "scrape_timestamp": "2024-07-21T15:30:00Z",
    "kg_version": "1.0.0",
    "pipeline_version": "2.3.1",
    "domain": "automotive",
    "total_nodes": 7,
    "total_relationships": 7,
    "confidence_threshold": 0.7,
    "processing_time_ms": 1250,
    "data_source": "tatamotors.com",
    "region": "India",
    "language": "en",
    "last_updated": "2024-07-21T15:30:00Z",
    "kg_generated_by": "knowledge_graph_pipeline_v2.3.1"
  }
}
```

---

## Appendix B: Sample Cypher Queries

### Production-Ready Cypher Query Collection

#### Query 1: Find all Tata vehicles with payload > 1500kg

```cypher
MATCH (c:Company {name: "Tata Motors"})-[:MANUFACTURES]->(v:Vehicle)
WHERE v.payload_kg > 1500
RETURN v.name AS vehicle_name,
       v.payload_kg AS payload_kg,
       v.gvw_kg AS gvw_kg,
       v.type AS vehicle_type,
       v.launch_year AS launch_year
ORDER BY v.payload_kg DESC
LIMIT 20;
```

#### Query 2: Find all diesel vehicles with specific features

```cypher
MATCH (v:Vehicle)-[:RUNS_ON]->(f:FuelType {type: "Diesel"})
MATCH (v)-[:HAS_FEATURE]->(feat:Feature {category: "Safety"})
WHERE v.payload_kg > 1000
RETURN v.name AS vehicle_name,
       v.payload_kg AS payload_kg,
       collect(feat.name) AS safety_features,
       count(feat) AS safety_feature_count
ORDER BY safety_feature_count DESC;
```

#### Query 3: Find competitors in pickup truck segment

```cypher
MATCH (v1:Vehicle {type: "Pickup Truck"})-[:COMPETES_WITH]->(v2:Vehicle {type: "Pickup Truck"})
WHERE v1.name CONTAINS "Tata"
RETURN v1.name AS tata_vehicle,
       v2.name AS competitor_vehicle,
       v2.payload_kg AS payload_kg,
       v2.price_usd AS price_usd
ORDER BY v2.payload_kg DESC;
```

#### Query 4: Calculate average payload by vehicle type

```cypher
MATCH (v:Vehicle)
RETURN v.type AS vehicle_type,
       avg(v.payload_kg) AS avg_payload_kg,
       min(v.payload_kg) AS min_payload_kg,
       max(v.payload_kg) AS max_payload_kg,
       count(v) AS vehicle_count
ORDER BY avg_payload_kg DESC;
```

#### Query 5: Find vehicles with specific engine specifications

```cypher
MATCH (v:Vehicle)-[:HAS_ENGINE]->(e:Engine)
WHERE e.capacity_cc >= 1500 AND e.power_bhp >= 70
RETURN v.name AS vehicle_name,
       e.type AS engine_type,
       e.capacity_cc AS capacity_cc,
       e.power_bhp AS power_bhp,
       e.fuel_type AS fuel_type
ORDER BY e.power_bhp DESC;
```

#### Query 6: Find all vehicles with warranty information

```cypher
MATCH (v:Vehicle)
WHERE exists(v.warranty_years)
RETURN v.name AS vehicle_name,
       v.warranty_years AS warranty_years,
       v.payload_kg AS payload_kg,
       v.type AS vehicle_type
ORDER BY v.warranty_years DESC;
```

#### Query 7: Complex query with multiple relationships

```cypher
MATCH (c:Company {name: "Tata Motors"})-[:MANUFACTURES]->(v:Vehicle)
MATCH (v)-[:HAS_ENGINE]->(e:Engine)
MATCH (v)-[:RUNS_ON]->(f:FuelType)
MATCH (v)-[:HAS_FEATURE]->(feat:Feature)
WHERE v.payload_kg > 1500 AND e.power_bhp > 60
RETURN v.name AS vehicle_name,
       v.payload_kg AS payload_kg,
       e.type AS engine_type,
       e.power_bhp AS power_bhp,
       f.type AS fuel_type,
       collect(feat.name) AS features,
       count(feat) AS feature_count
ORDER BY v.payload_kg DESC;
```

---

## Appendix C: Error Handling and Edge Cases

### Common Error Scenarios and Solutions

#### Error 1: Missing Required Fields

**Scenario**: Vehicle node missing payload_kg property

**Detection**: Data type validation fails

**Solution**:
```python
def handle_missing_payload(node):
    if "payload_kg" not in node["properties"]:
        # Use default value or infer from GVW
        if "gvw_kg" in node["properties"]:
            node["properties"]["payload_kg"] = int(node["properties"]["gvw_kg"] * 0.6)
        else:
            node["properties"]["payload_kg"] = 1000  # Default value
    return node
```

#### Error 2: Invalid Data Types

**Scenario**: payload_kg stored as string instead of integer

**Detection**: Data type validation

**Solution**:
```python
def fix_data_types(node):
    if "payload_kg" in node["properties"]:
        if isinstance(node["properties"]["payload_kg"], str):
            node["properties"]["payload_kg"] = int(node["properties"]["payload_kg"].replace(" kg", ""))
    return node
```

#### Error 3: Duplicate Nodes

**Scenario**: Same vehicle appears twice with different IDs

**Detection**: Duplicate detection in validation

**Solution**:
```python
def merge_duplicates(nodes):
    merged = {}
    for node in nodes:
        if node["id"] not in merged:
            merged[node["id"]] = node
        else:
            # Merge properties from duplicate
            for key, value in node["properties"].items():
                if key not in merged[node["id"]]["properties"]:
                    merged[node["id"]]["properties"][key] = value
    return list(merged.values())
```

#### Error 4: Broken Relationship References

**Scenario**: Relationship references node that doesn't exist

**Solution**:
```python
def validate_relationships(relationships, nodes):
    valid_relationships = []
    node_ids = {node["id"] for node in nodes}

    for rel in relationships:
        if rel["source"] in node_ids and rel["target"] in node_ids:
            valid_relationships.append(rel)
        else:
            print(f"Warning: Broken relationship {rel['type']} - "
                  f"source: {rel['source']}, target: {rel['target']}")

    return valid_relationships
```

#### Error 5: Low Confidence Scores

**Scenario**: Entity extracted with confidence < 0.7

**Solution**:
```python
def filter_low_confidence(nodes, relationships, threshold=0.7):
    filtered_nodes = [n for n in nodes if n["confidence"] >= threshold]
    filtered_rels = [r for r in relationships if r["confidence"] >= threshold]
    return filtered_nodes, filtered_rels
```

#### Error 6: HTML Parsing Failures

**Scenario**: Scraper fails to extract data from page

**Solution**:
```python
def handle_scraping_failure(url):
    retry_count = 0
    max_retries = 3

    while retry_count < max_retries:
        try:
            data = scrape_website(url)
            return data
        except Exception as e:
            retry_count += 1
            print(f"Scraping failed (attempt {retry_count}): {e}")
            time.sleep(2 ** retry_count)  # Exponential backoff

    # Fallback to cached data or manual entry
    return get_cached_data(url) or create_fallback_data(url)
```

---

## Appendix D: Performance Optimization Techniques

### Production-Grade Performance Optimizations

#### 1. Batch Processing

**Problem**: Individual Cypher statements are slow

**Solution**: Use UNWIND for batch operations
```cypher
// Batch insert nodes
UNWIND $nodes AS node
MERGE (n:{node.label} {id: node.id})
SET n += node.properties
SET n.updated_at = datetime();
```

#### 2. Parallel Processing

**Problem**: Sequential processing is slow

**Solution**: Use Python multiprocessing
```python
from multiprocessing import Pool

def process_batch(batch):
    # Process nodes or relationships
    return generate_cypher(batch)

# Split work into chunks
with Pool(processes=4) as pool:
    results = pool.map(process_batch, chunks)
```

#### 3. Index Optimization

**Problem**: Slow lookups on large graphs

**Solution**: Create targeted indexes
```cypher
// Create composite index for common queries
CREATE INDEX vehicle_payload_type IF NOT EXISTS
FOR (v:Vehicle)
ON (v.payload_kg, v.type);
```

#### 4. Query Caching

**Problem**: Repeated queries waste resources

**Solution**: Cache frequent queries
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_vehicle_query(vehicle_id):
    return f"MATCH (v:Vehicle {{id: '{vehicle_id}'}}) RETURN v"
```

#### 5. Memory Management

**Problem**: Large graphs consume too much memory

**Solution**: Use Neo4j memory settings
```yaml
# neo4j.conf settings
dbms.memory.heap.initial_size=4g
dbms.memory.heap.max_size=8g
dbms.memory.pagecache.size=2g
```

#### 6. Connection Pooling

**Problem**: Database connection overhead

**Solution**: Reuse connections
```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687",
                          auth=("neo4j", "password"),
                          max_connection_pool_size=50)
```

#### 7. Bulk Data Loading

**Problem**: Loading large datasets

**Solution**: Use Neo4j's LOAD CSV
```cypher
// Load nodes from CSV
LOAD CSV WITH HEADERS FROM 'file:///nodes.csv' AS row
MERGE (n:{row.label} {id: row.id})
SET n += row.properties;
```

---

## Implementation Checklist

### For Developers: How to Use This Documentation

- [ ] **Read Sections 1-3**: Understand the complete pipeline architecture
- [ ] **Study Section 16**: Review the project folder structure
- [ ] **Implement Scraper**: Build or adapt a web scraper for your target website
- [ ] **Create Cleaning Pipeline**: Implement HTML → Text → Structured content transformation
- [ ] **Build Extraction Module**: Use rule-based or LLM-based extraction
- [ ] **Implement Entity Detection**: Create entity recognition rules for your domain
- [ ] **Develop Relationship Detection**: Implement relationship extraction logic
- [ ] **Set Up Validation**: Create schema and business rule validators
- [ ] **Generate Cypher**: Build Cypher generation from Knowledge Graph JSON
- [ ] **Configure Neo4j**: Set up constraints, indexes, and database
- [ ] **Test Pipeline**: Run end-to-end with sample data
- [ ] **Optimize Performance**: Apply batch processing and indexing
- [ ] **Deploy**: Set up production monitoring and logging

---

## Final Notes

### Key Takeaways

1. **Knowledge Graph JSON is the critical intermediate representation** - it enables validation, debugging, and transformation

2. **MERGE is essential** - prevents duplicates and ensures idempotent operations

3. **Validation is non-negotiable** - prevents invalid data from entering your graph

4. **Graph RAG provides superior context** - structured retrieval reduces hallucinations

5. **Production-grade structure matters** - proper folder organization enables team collaboration

### Next Steps

1. **Start small**: Implement the pipeline for one product page
2. **Iterate**: Add more entity types and relationships
3. **Scale**: Process multiple pages and domains
4. **Optimize**: Apply performance improvements
5. **Monitor**: Set up logging and error tracking

### Resources

- **Neo4j Documentation**: https://neo4j.com/docs/
- **Python Neo4j Driver**: https://neo4j.com/docs/python-manual/current/
- **BeautifulSoup**: https://www.crummy.com/software/BeautifulSoup/
- **spaCy**: https://spacy.io/
- **JSON Schema**: https://json-schema.org/

---

**Document Version**: 1.0.0
**Last Updated**: July 21, 2024
**Author**: Knowledge Graph Pipeline Team
**License**: MIT

---

## Section 1.3 — Weekly Update Pipeline: Automated Knowledge Graph Refresh

> **Added**: 2026-07-27 as part of the GT2 Agent Architecture Consolidation.

### Overview

The Weekly Update Pipeline ensures the Knowledge Graph stays current without manual intervention. It automatically discovers, validates, and merges new OEM product data into Neo4j every Sunday at 2 AM, then syncs the JSON file-based store as a backup.

---

### How It Works — Step by Step

```
Sunday 2:00 AM (UTC)
       │
       ▼
┌──────────────────┐
│  APScheduler     │  ← Cron: 0 2 * * 0
│  weekly_update.py│
└───────┬──────────┘
        │
        ▼ calls
┌──────────────────────┐
│  SyncOrchestrator    │  ← services/sync_service.py
│  .run_weekly_sync()  │
└───────┬──────────────┘
        │  for each item in source_data
        ▼
┌──────────────────────────┐
│  KnowledgeSyncService    │  ← knowledge/sync_service.py
│  .ingest_knowledge()     │
└───────┬──────────────────┘
        │
   ┌────┴──────┐
   │           │
   ▼           ▼
Neo4j        JSON
(MERGE)    (file sync)
```

---

### 1. Trigger — APScheduler Cron

**File:** `apps/backend/app/tasks/weekly_update.py`

The scheduler is configured using `APScheduler`'s `AsyncIOScheduler`, which runs inside the FastAPI event loop (no separate process needed).

```python
scheduler.add_job(
    weekly_update_job,
    'cron',
    day_of_week='sun',  # Every Sunday
    hour=2,             # 2:00 AM UTC
    minute=0
)
```

When the cron fires, `weekly_update_job()` is called. This function:
1. Prepares the `source_data` payload — a list of structured dicts representing entities to sync (type, data, source name)
2. Instantiates `KnowledgeSyncService` and `SyncOrchestrator`
3. Calls `orchestrator.run_weekly_sync(source_data)`
4. Logs the final success/error counts for audit

---

### 2. Orchestration — SyncOrchestrator

**File:** `apps/backend/app/services/sync_service.py`

`SyncOrchestrator.run_weekly_sync()` iterates over the incoming batch and for each item:

- Extracts `entity_type`, `data`, and `source`
- **Conflict Detection:** If two sources disagree on a field, the entry with the newer `updated_at` timestamp wins (Neo4j node is updated in place)
- **Duplicate Detection:** `KnowledgeSyncService` uses `MERGE` Cypher — if a node with the same `id` already exists, it is updated; no new node is created
- Calls `KnowledgeSyncService.ingest_knowledge()` for the actual write
- Catches exceptions per-item — a single item failure does not abort the entire batch; the error count is logged and the batch continues

**Audit Output:**
```json
{ "success": 47, "error": 2 }
```

---

### 3. Ingestion — KnowledgeSyncService

**File:** `apps/backend/app/knowledge/sync_service.py`

`ingest_knowledge()` is the single point of entry for all newly discovered or updated knowledge. It:

1. **Applies Versioning Metadata** via `_apply_versioning()`:
   - Sets `created_at` if the node is new
   - Always updates `updated_at` to the current UTC timestamp
   - Increments `version` counter
   - Records `source` and `confidence` score (0–100)
   - Sets `verified = True` if `confidence >= 95.0`

2. **Syncs to Neo4j** via `_sync_neo4j()`:
   - Issues `MERGE (n:EntityType {id: $id}) SET n += $props` Cypher
   - Uses parameterised queries (safe from injection)
   - Incremental upsert — existing nodes are updated, new nodes are created

3. **Syncs to JSON** via `_sync_json()`:
   - After the Neo4j write commits, the corresponding JSON file is updated
   - JSON serves as the read fallback layer when Neo4j is unavailable

4. **Syncs to SQLite** via `_sync_sqlite()`:
   - Maintains a relational backup for structured queries and audit logs

---

### 4. Schema Enforcement — KnowledgeGraphAgent

**File:** `apps/backend/app/agents/knowledge_graph.py`

Before any weekly update writes, `KnowledgeGraphAgent.initialize_schema()` is called at app startup to apply:
- **UNIQUE constraints** on `id` fields for all node labels
- **Indexes** on `name`, `city`, `category` for fast lookups

This ensures that even if the weekly update introduces duplicate IDs, Neo4j will reject them at the constraint level before any bad data enters the graph.

---

### 5. Rollback Strategy

If a batch item fails during Neo4j write:
- The item is skipped and logged (`error_count += 1`)
- The `KnowledgeSyncService` does NOT apply a partial write — the `MERGE + SET` Cypher is atomic per node
- JSON sync is only triggered after a successful Neo4j commit, so JSON and Neo4j are never out of sync from a failed write
- If `error_count / total_count > 1%`, the Monitoring Agent raises an alert

**Manual Rollback:**
```bash
# Neo4j: Restore from last backup
neo4j-admin database restore neo4j --from-path=/backups/pre-weekly

# JSON: Restore from versioned backup
rsync -av /backups/json/latest/ /data/json/
```

---

### 6. What Data Gets Updated

The weekly job currently processes:
- **OEM entities** — Tata Motors, Mahindra, Ashok Leyland, etc.
- **Product entries** — New or updated vehicle specs
- **Dealer network** — New dealership registrations or location changes
- **Regulatory updates** — Emissions norms, certification changes

In production, `source_data` will be fetched from:
1. Configured OEM API endpoints
2. Government regulatory portals
3. The Discovery Agent's cached results from high-traffic queries during the week

---

### 7. Monitoring

Every weekly run is tracked by the `MonitoringAgent`:
- Total items processed
- Success vs. error count
- Sync duration
- Alert if error rate exceeds 1% threshold

Results are available in the Token Dashboard under the "Sync History" tab.

---

### Sequence Diagram

```
APScheduler          SyncOrchestrator      KnowledgeSyncService       Neo4j          JSON
     │                      │                       │                    │              │
     │─── cron fires ───────►                       │                    │              │
     │                      │── run_weekly_sync() ──►                    │              │
     │                      │                       │── _apply_ver() ────►              │
     │                      │                       │── _sync_neo4j() ───► MERGE node   │
     │                      │                       │                    │◄─ commit ────│
     │                      │                       │── _sync_json() ─────────────────► │
     │                      │◄── {success, error} ──│                    │              │
     │◄── audit log ─────────                       │                    │              │
```