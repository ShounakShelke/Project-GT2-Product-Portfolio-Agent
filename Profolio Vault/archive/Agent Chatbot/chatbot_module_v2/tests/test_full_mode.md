# test_full_mode.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_full_mode.py`

## Imports
- `os`
- `pytest`
- `app.orchestrator`

## Classes

## Functions
- `setup_env`
- `test_full_mode`

## Source Code
```python
import os
import pytest
from app.orchestrator import AgentOrchestrator

@pytest.fixture(autouse=True)
def setup_env():
    # Enable all
    os.environ["NEO4J_URI"] = "bolt://localhost:7687"
    os.environ["SQLITE_DB_PATH"] = "data/company_products.db"

def test_full_mode():
    orchestrator = AgentOrchestrator()
    response = orchestrator.process_query("Full system query.")
    assert response is not None
    assert "Formatted response" in response

```
