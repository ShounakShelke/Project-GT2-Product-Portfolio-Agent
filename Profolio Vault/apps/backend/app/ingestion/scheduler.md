# scheduler.py

**Path:** `apps\backend\app\ingestion\scheduler.py`

## Imports
- `dataclasses`
- `datetime`
- `app.services.oem_coverage`

## Classes
- `ScheduledIngestionJob`
- `ContinuousIngestionScheduler`

## Functions
- `__init__`
- `daily_jobs`

## Source Code
```python
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from app.services.oem_coverage import OemCoverageService


@dataclass(frozen=True)
class ScheduledIngestionJob:
    oem: str
    phase: str
    frequency: str
    nextRun: str
    priority: int
    reason: str
    targets: list[str] = field(default_factory=list)


class ContinuousIngestionScheduler:
    """Creates deterministic daily ingestion jobs for crawlable OEMs."""

    def __init__(self) -> None:
        self.coverage = OemCoverageService()

    def daily_jobs(self) -> list[ScheduledIngestionJob]:
        now = datetime.now(timezone.utc)
        jobs: list[ScheduledIngestionJob] = []
        for snapshot in self.coverage.snapshots():
            if snapshot.supportLevel >= 5:
                phase = "monitor_changes"
                priority = 3
                reason = "Research-ready OEM; monitor for changed pages, PDFs, and specifications."
            elif snapshot.supportLevel >= 1:
                phase = "discover_ingest_extract"
                priority = 1
                reason = "OEM has official crawl seeds but needs recursive crawl, PDF ingestion, and extraction."
            else:
                phase = "registry_enrichment"
                priority = 0
                reason = "OEM needs official domain discovery before crawl."
            jobs.append(
                ScheduledIngestionJob(
                    oem=snapshot.oem,
                    phase=phase,
                    frequency="daily",
                    nextRun=(now + timedelta(days=1)).isoformat(),
                    priority=priority,
                    reason=reason,
                    targets=snapshot.discoveredUrls[:8],
                )
            )
        return sorted(jobs, key=lambda job: (job.priority, job.oem))

```
