# test_queries.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\test_queries.py`

## Imports
- `os`
- `app.orchestrator`
- `app.logger`

## Classes

## Functions
- `run_tests`

## Source Code
```python
import os
from app.orchestrator import AgentOrchestrator
from app.logger import get_logger

logger = get_logger(__name__)

def run_tests():
    orchestrator = AgentOrchestrator()
    queries = [
        "what is the payload of intra v50",
        "create portfolio of tata motors cv",
        "tell me about tata motors cv"
    ]
    
    for q in queries:
        logger.info(f"\n--- Testing Query: '{q}' ---")
        try:
            response = orchestrator.process_query(q)
            logger.info(f"Response: {response}")
        except Exception as e:
            logger.error("Failed", exc_info=True)

if __name__ == "__main__":
    run_tests()

```
