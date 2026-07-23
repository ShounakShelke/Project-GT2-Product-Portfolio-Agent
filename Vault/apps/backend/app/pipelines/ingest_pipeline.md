# ingest_pipeline.py

**Path:** `apps\backend\app\pipelines\ingest_pipeline.py`

## Imports
- `pathlib`
- `typing`
- `app.services.graph_ingestion`

## Classes
- `IngestPipeline`

## Functions
- `__init__`

## Source Code
```python
from pathlib import Path
from typing import Any

from app.services.graph_ingestion import GraphIngestionService, IngestionResult


class IngestPipeline:
    def __init__(self, ingestion: GraphIngestionService | None = None) -> None:
        self.ingestion = ingestion or GraphIngestionService()

    async def run_json(
        self, path: str | Path, *, oem: str = "Tata Motors", brand: str = "Tata Motors CV"
    ) -> IngestionResult:
        return await self.ingestion.ingest_json(path, oem=oem, brand=brand)

    async def run_csv(self, path: str | Path, *, oem: str, brand: str) -> IngestionResult:
        return await self.ingestion.ingest_csv(path, oem=oem, brand=brand)

    async def run_api(self, rows: list[dict[str, Any]], *, oem: str, brand: str) -> IngestionResult:
        return await self.ingestion.ingest_api(rows, oem=oem, brand=brand)

    async def run_upload(
        self, content: bytes, filename: str, *, oem: str, brand: str
    ) -> IngestionResult:
        return await self.ingestion.ingest_manual_upload(content, filename, oem=oem, brand=brand)

```
