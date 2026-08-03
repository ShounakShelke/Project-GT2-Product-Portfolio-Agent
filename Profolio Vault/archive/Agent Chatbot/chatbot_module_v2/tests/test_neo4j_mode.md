# test_neo4j_mode.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_neo4j_mode.py`

## Imports
- `os`
- `pytest`
- `app.orchestrator`

## Classes

## Functions
- `setup_env`
- `test_neo4j_mode`

## Source Code
```python
import os
import pytest
from app.orchestrator import AgentOrchestrator

@pytest.fixture(autouse=True)
def setup_env():
    # Disable SQLite, Enable Neo4j
    os.environ["NEO4J_URI"] = "bolt://localhost:7687"
    os.environ["SQLITE_DB_PATH"] = "/invalid/path/db.sqlite"

def test_neo4j_mode():
    orchestrator = AgentOrchestrator()
    response = orchestrator.process_query("Graph relations query.")
    assert response is not None
    assert "Formatted response" in response

```
