# populate_kb.py

**Path:** `apps\backend\Chatbot_v2\core\scripts\populate_kb.py`

## Imports
- `json`
- `os`
- `sys`
- `app.logger`
- `agents.deep_research_agent`
- `services.json_kg_service`
- `services.sqlite_service`
- `services.neo4j_service`

## Classes

## Functions
- `main`

## Source Code
```python
import json
import os
import sys
from app.logger import get_logger

# Add root to path to allow imports from services/agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.deep_research_agent import DeepResearchAgent
from services.json_kg_service import JsonKnowledgeGraphService
from services.sqlite_service import SQLiteService
from services.neo4j_service import Neo4jService

logger = get_logger(__name__)


def main():
    logger.info("Starting Knowledge Base Population Process...")

    # Initialize Services
    researcher = DeepResearchAgent()
    json_kg = JsonKnowledgeGraphService()
    sqlite = SQLiteService()
    neo4j = Neo4jService()

    # Load Schema and Company List
    schema_path = "config/kg_schema.json"
    if not os.path.exists(schema_path):
        logger.error(f"Schema file not found at {schema_path}")
        return

    with open(schema_path := schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)

    companies = schema.get("Companies", [])
    logger.info(f"Found {len(companies)} companies to research.")

    for company in companies:
        try:
            logger.info(f"--- Processing {company} ---")

            # 1. Perform Deep Research
            company_data = researcher.research_company(company)

            # 2. Update JSON KG
            # Update OEM
            oem_info = company_data.get("OEM", {})
            oem_info["name"] = company
            json_kg.update("oems", oem_info)

            # Update Vehicles
            for vehicle in company_data.get("Vehicles", []):
                vehicle["oem"] = company
                json_kg.update("products", vehicle)

            # 3. Update SQLite
            # We use a generic update method or create specific tables
            # For this implementation, we'll store as JSON blobs in SQLite for flexibility
            # or use the existing update method if available.
            sqlite.update({"oem": company, "data": company_data["OEM"]})
            for vehicle in company_data.get("Vehicles", []):
                sqlite.update({"vehicle": vehicle["model_name"], "oem": company, "data": vehicle})

            # 4. Update Neo4j
            # Create OEM node and Vehicle nodes with relationships
            neo4j.update(
                {
                    "oem": company,
                    "details": company_data["OEM"],
                    "vehicles": company_data["Vehicles"],
                }
            )

            logger.info(f"Successfully populated data for {company}")

        except Exception as e:
            logger.error(f"Failed to populate data for {company}: {e}", exc_info=True)

    logger.info("Knowledge Base Population Complete.")


if __name__ == "__main__":
    main()

```
