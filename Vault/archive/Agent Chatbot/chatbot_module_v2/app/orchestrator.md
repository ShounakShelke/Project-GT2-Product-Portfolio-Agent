# orchestrator.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\app\orchestrator.py`

## Imports
- `app.logger`
- `pipelines.rag_pipeline`

## Classes
- `AgentOrchestrator`

## Functions
- `__init__`
- `process_query`

## Source Code
```python
from app.logger import get_logger
from pipelines.rag_pipeline import RAGPipeline

logger = get_logger(__name__)

class AgentOrchestrator:
    def __init__(self):
        self.rag_pipeline = RAGPipeline()
        
    def process_query(self, query: str) -> str:
        logger.info(f"Orchestrator received query: {query}")
        try:
            response = self.rag_pipeline.generate_response(query)
            return response
        except Exception as e:
            logger.error("Error processing query", exc_info=True)
            return "I apologize, but I encountered an error processing your query."

```
