# retrieval_agent.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\agents\retrieval_agent.py`

## Imports
- `app.logger`

## Classes
- `RetrievalAgent`

## Functions
- `__init__`
- `retrieve`

## Source Code
```python
from app.logger import get_logger

logger = get_logger(__name__)

class RetrievalAgent:
    def __init__(self, vector_service, sqlite_service):
        self.vector_service = vector_service
        self.sqlite_service = sqlite_service

    def retrieve(self, plan):
        logger.info("Executing Retrieval Agent strategy")
        query = plan.get("query")
        
        vector_results = self.vector_service.search(query)
        sqlite_results = self.sqlite_service.search(query)
        
        return {
            "vector": vector_results,
            "sqlite": sqlite_results
        }

```
