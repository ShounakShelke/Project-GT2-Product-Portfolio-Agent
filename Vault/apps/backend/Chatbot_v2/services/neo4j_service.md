# neo4j_service.py

**Path:** `apps\backend\Chatbot_v2\services\neo4j_service.py`

## Imports
- `os`
- `json`
- `time`
- `neo4j`
- `app.logger`

## Classes
- `Neo4jService`

## Functions
- `__init__`
- `_save_status`
- `verify_neo4j_connection`
- `_test_connection`
- `search`
- `get_oem_relationships`
- `update`
- `close`

## Source Code
```python
import os
import json
import time
from neo4j import GraphDatabase
from app.logger import get_logger

logger = get_logger(__name__)


class Neo4jService:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.user = os.getenv("NEO4J_USER", "neo4j")
        self.password = os.getenv("NEO4J_PASSWORD", "password")
        self.database = os.getenv("NEO4J_DATABASE", "productdetails")
        self.enabled = True
        self.driver = None
        self.status_file = "data/neo4j_status.json"
        self._test_connection()

    def _save_status(self, enabled, reason=""):
        status = {
            "enabled": enabled,
            "reason": reason,
            "last_attempt": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        try:
            os.makedirs(os.path.dirname(self.status_file), exist_ok=True)
            with open(self.status_file, "w") as f:
                json.dump(status, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save neo4j status: {e}")

    def verify_neo4j_connection(self):
        max_retries = 3
        backoff = 1

        for attempt in range(max_retries):
            try:
                self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
                self.driver.verify_connectivity()
                logger.info("Neo4j connection successful.")
                self.enabled = True
                self._save_status(True, "connected")
                return True
            except Exception as e:
                err_msg = str(e)
                # Specific check for auth limit
                if (
                    "AuthenticationRateLimit" in err_msg
                    or "authentication failure" in err_msg.lower()
                    or "unauthorized" in err_msg.lower()
                ):
                    logger.warning(
                        "[WARNING] Neo4j authentication failed. Running in JSON/SQLite mode."
                    )
                    self.enabled = False
                    self.driver = None
                    self._save_status(False, "authentication failed")
                    return False

                if attempt < max_retries - 1:
                    time.sleep(backoff)
                    backoff *= 2
                else:
                    logger.warning(
                        f"[WARNING] Neo4j connection failed after {max_retries} attempts. Running in JSON/SQLite mode."
                    )
                    self.enabled = False
                    self.driver = None
                    self._save_status(False, "connection failed")
                    return False

    def _test_connection(self):
        self.verify_neo4j_connection()

    def search(self, query):
        if not self.enabled:
            return []
        # Mock search
        return []

    def get_oem_relationships(self, oem: str):
        if not self.enabled:
            return []
        # Return mock or perform real cypher query
        return []

    def update(self, data):
        if not self.enabled:
            return False
        # Mock update
        return True

    def close(self):
        if self.driver:
            self.driver.close()

```
