# relationship_updater.py

**Path:** `apps\backend\app\pipelines\relationship_updater.py`

## Imports
- `app.services.graph_sync`

## Classes
- `RelationshipUpdater`

## Functions
- `__init__`

## Source Code
```python
from app.services.graph_sync import GraphSyncService


class RelationshipUpdater:
    def __init__(self, sync: GraphSyncService | None = None) -> None:
        self.sync = sync or GraphSyncService()

    async def recalculate(self) -> None:
        await self.sync.refresh_relationships()

    async def refresh_jobs(self) -> dict[str, str]:
        await self.recalculate()
        return {"relationship_refresh": "completed"}

```
