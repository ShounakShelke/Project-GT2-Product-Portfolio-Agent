# graph_scheduler.py

**Path:** `apps\backend\app\pipelines\graph_scheduler.py`

## Imports
- `asyncio`
- `logging`
- `collections.abc`
- `dataclasses`
- `app.pipelines.relationship_updater`
- `app.pipelines.sync_pipeline`
- `app.services.graph_ingestion`

## Classes
- `ScheduledJob`
- `GraphScheduler`

## Functions
- `__init__`
- `jobs`
- `stop`

## Source Code
```python
import asyncio
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from app.pipelines.relationship_updater import RelationshipUpdater
from app.pipelines.sync_pipeline import SyncPipeline
from app.services.graph_ingestion import DEFAULT_TATA_PATH

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ScheduledJob:
    name: str
    interval_seconds: int
    handler: Callable[[], Awaitable[object]]


class GraphScheduler:
    def __init__(
        self, sync: SyncPipeline | None = None, relationships: RelationshipUpdater | None = None
    ) -> None:
        self.sync = sync or SyncPipeline()
        self.relationships = relationships or RelationshipUpdater()
        self._running = False

    def jobs(self) -> list[ScheduledJob]:
        return [
            ScheduledJob(
                "incremental_tata_sync", 3600, lambda: self.sync.incremental_sync(DEFAULT_TATA_PATH)
            ),
            ScheduledJob("relationship_refresh", 21600, self.relationships.refresh_jobs),
        ]

    async def run_forever(self) -> None:
        self._running = True
        while self._running:
            for job in self.jobs():
                try:
                    await job.handler()
                except Exception:
                    logger.exception("Scheduled graph job failed: %s", job.name)
            await asyncio.sleep(60)

    def stop(self) -> None:
        self._running = False

```
