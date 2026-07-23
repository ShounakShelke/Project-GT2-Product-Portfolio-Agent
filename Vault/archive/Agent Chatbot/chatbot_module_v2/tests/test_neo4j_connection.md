# test_neo4j_connection.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_neo4j_connection.py`

## Imports
- `pytest`
- `os`
- `json`
- `services.neo4j_service`
- `unittest.mock`
- `neo4j.exceptions`

## Classes

## Functions
- `test_neo4j_auth_failure_graceful`
- `test_neo4j_connection_retry`

## Source Code
```python
import pytest
import os
import json
from services.neo4j_service import Neo4jService
from unittest.mock import patch, MagicMock
from neo4j.exceptions import AuthError, ServiceUnavailable

@patch("services.neo4j_service.GraphDatabase.driver")
def test_neo4j_auth_failure_graceful(mock_driver, tmp_path):
    # Simulate an authentication error which should fail fast
    mock_driver.side_effect = Exception("Neo.ClientError.Security.AuthenticationRateLimit")
    
    with patch.dict(os.environ, {"NEO4J_URI": "bolt://localhost:7687"}):
        service = Neo4jService()
        service.status_file = str(tmp_path / "neo4j_status.json")
        result = service.verify_neo4j_connection()
        
        assert result is False
        assert service.enabled is False
        
        # Should have saved status
        with open(service.status_file, "r") as f:
            status = json.load(f)
            assert status["enabled"] is False
            assert status["reason"] == "authentication failed"

@patch("services.neo4j_service.GraphDatabase.driver")
@patch("services.neo4j_service.time.sleep")
def test_neo4j_connection_retry(mock_sleep, mock_driver, tmp_path):
    # Simulate temporary connection failure, then success
    mock_driver_instance = MagicMock()
    # first call fails with general error, second succeeds (in init)
    # third call succeeds (explicit call)
    mock_driver.side_effect = [
        ServiceUnavailable("Connection refused"), 
        mock_driver_instance, 
        mock_driver_instance
    ]
    
    with patch.dict(os.environ, {"NEO4J_URI": "bolt://localhost:7687"}):
        service = Neo4jService()
        service.status_file = str(tmp_path / "neo4j_status.json")
        result = service.verify_neo4j_connection()
        
        assert result is True
        assert service.enabled is True

```
