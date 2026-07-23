# sync_pipeline.py

**Path:** `apps\backend\app\pipelines\sync_pipeline.py`

## Imports
- `pathlib`
- `app.services.graph_ingestion`
- `app.services.graph_sync`

## Classes
- `SyncPipeline`

## Functions
- `__init__`
- `change_status`

## Source Code
```python
from pathlib import Path

from app.services.graph_ingestion import IngestionResult
from app.services.graph_sync import GraphSyncService


class SyncPipeline:
    def __init__(self, sync: GraphSyncService | None = None) -> None:
        self.sync = sync or GraphSyncService()

    async def incremental_sync(
        self, path: str | Path, *, oem: str = "Tata Motors", brand: str = "Tata Motors CV"
    ) -> IngestionResult | None:
        return await self.sync.sync_json_if_changed(path, oem=oem, brand=brand)

    def change_status(self, path: str | Path) -> dict:
        return self.sync.detect_changes(path)

    async def recover_failed_ingestion(
        self,
        path: str | Path,
        *,
        oem: str = "Tata Motors",
        brand: str = "Tata Motors CV",
        attempts: int = 3,
    ) -> IngestionResult:
        last_error: Exception | None = None
        for _ in range(attempts):
            try:
                result = await self.sync.ingestion.ingest_json(path, oem=oem, brand=brand)
                await self.sync.refresh_relationships()
                return result
            except Exception as exc:
                last_error = exc
        assert last_error is not None
        raise last_error

```
