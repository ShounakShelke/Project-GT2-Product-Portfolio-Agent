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
