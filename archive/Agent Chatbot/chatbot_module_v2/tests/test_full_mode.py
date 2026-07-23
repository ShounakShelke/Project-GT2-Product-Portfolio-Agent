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
