import os
import pytest
from app.orchestrator import AgentOrchestrator

@pytest.fixture(autouse=True)
def setup_env():
    # Force json only mode by disabling sqlite and neo4j (via invalid paths or monkeypatch)
    os.environ["NEO4J_URI"] = "bolt://invalid:7687"
    os.environ["SQLITE_DB_PATH"] = "/invalid/path/db.sqlite"

def test_json_only_mode():
    orchestrator = AgentOrchestrator()
    response = orchestrator.process_query("What is the top speed of Vehicle X?")
    assert response is not None
    assert "Formatted response" in response
