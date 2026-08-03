# kg_agent.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\agents\kg_agent.py`

## Imports
- `app.logger`

## Classes
- `KGAgent`

## Functions
- `__init__`
- `query_kg`

## Source Code
```python
from app.logger import get_logger

logger = get_logger(__name__)

class KGAgent:
    def __init__(self, json_kg_service, neo4j_service):
        self.json_kg_service = json_kg_service
        self.neo4j_service = neo4j_service

    def query_kg(self, plan):
        logger.info("Executing KG retrieval strategy")
        query = plan.get("query")
        
        json_results = self.json_kg_service.search(query)
        neo4j_results = self.neo4j_service.search(query)
        
        return {
            "json": json_results,
            "neo4j": neo4j_results
        }

```
