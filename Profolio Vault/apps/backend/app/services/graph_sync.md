# graph_sync.py

**Path:** `apps\backend\app\services\graph_sync.py`

## Imports
- `hashlib`
- `json`
- `datetime`
- `pathlib`
- `typing`
- `app.core.config`
- `app.services.graph_ingestion`

## Classes
- `GraphSyncService`

## Functions
- `__init__`
- `detect_changes`
- `_fingerprint`
- `_load_state`
- `_save_state`

## Source Code
```python
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.services.graph_ingestion import GraphIngestionService, IngestionResult


class GraphSyncService:
    def __init__(self, ingestion: GraphIngestionService | None = None) -> None:
        self.ingestion = ingestion or GraphIngestionService()
        self.settings = get_settings()
        self.state_path = Path(self.settings.graph_sync_state_path)

    async def sync_json_if_changed(
        self, path: str | Path, *, oem: str = "Tata Motors", brand: str = "Tata Motors CV"
    ) -> IngestionResult | None:
        source = Path(path)
        fingerprint = self._fingerprint(source)
        state = self._load_state()
        key = str(source.resolve())
        if state.get(key, {}).get("fingerprint") == fingerprint:
            return None
        result = await self.ingestion.ingest_json(source, oem=oem, brand=brand)
        state[key] = {
            "fingerprint": fingerprint,
            "synced_at": datetime.now(timezone.utc).isoformat(),
            "products": result.products,
        }
        self._save_state(state)
        return result

    async def refresh_relationships(self) -> None:
        await self.ingestion.repository.graph.execute_write(RELATIONSHIP_REFRESH)

    def detect_changes(self, path: str | Path) -> dict[str, Any]:
        source = Path(path)
        fingerprint = self._fingerprint(source)
        state = self._load_state().get(str(source.resolve()), {})
        return {
            "changed": state.get("fingerprint") != fingerprint,
            "previous": state,
            "current_fingerprint": fingerprint,
        }

    def _fingerprint(self, path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def _load_state(self) -> dict[str, Any]:
        if not self.state_path.exists():
            return {}
        return json.loads(self.state_path.read_text(encoding="utf-8"))

    def _save_state(self, state: dict[str, Any]) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")


RELATIONSHIP_REFRESH = """
MATCH (p:Product)
OPTIONAL MATCH (p)-[:PRODUCT_USES_TECHNOLOGY]->(t:Technology)
OPTIONAL MATCH (p)-[:PRODUCT_TARGETS_SEGMENT]->(s:MarketSegment)
WITH p, collect(DISTINCT t.name) AS tech, collect(DISTINCT s.name) AS segments
SET p.relationship_refreshed_at = datetime(), p.technology_profile = tech, p.segment_profile = segments
"""

```
