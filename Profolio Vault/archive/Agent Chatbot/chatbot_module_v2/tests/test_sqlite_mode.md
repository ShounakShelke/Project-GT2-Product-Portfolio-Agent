# test_sqlite_mode.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_sqlite_mode.py`

## Imports
- `os`
- `pytest`
- `app.orchestrator`

## Classes

## Functions
- `setup_env`
- `test_sqlite_mode`

## Source Code
```python
import os
import pytest
from app.orchestrator import AgentOrchestrator

@pytest.fixture(autouse=True)
def setup_env():
    # Enable SQLite, disable Neo4j
    os.environ["NEO4J_URI"] = "bolt://invalid:7687"
    os.environ["SQLITE_DB_PATH"] = "data/company_products.db"

def test_sqlite_mode():
    orchestrator = AgentOrchestrator()
    response = orchestrator.process_query("Tell me about SQLite features.")
    assert response is not None
    assert "Formatted response" in response

```
