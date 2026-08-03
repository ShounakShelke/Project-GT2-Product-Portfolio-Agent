# storage_service.py

**Path:** `apps\backend\app\services\storage_service.py`

## Imports
- `json`
- `re`
- `pathlib`
- `app.core.config`
- `app.ingestion.framework`
- `app.schemas.research`

## Classes
- `StorageService`

## Functions
- `__init__`
- `store_documents`
- `store_extractions`
- `store_ingestion_record`
- `store_report`
- `_safe`

## Source Code
```python
import json
import re
from pathlib import Path

from app.core.config import get_settings
from app.ingestion.framework import IngestionRecord
from app.schemas.research import AgentReport, ExtractedProduct, RawDocument


class StorageService:
    def __init__(self) -> None:
        self.root = Path(get_settings().storage_root)
        for name in ("raw", "ingested", "extracted", "logs"):
            (self.root / name).mkdir(parents=True, exist_ok=True)

    def store_documents(self, documents: list[RawDocument]) -> None:
        for doc in documents:
            path = (
                self.root / "raw" / f"{self._safe(doc.metadata.get('title', doc.source_url))}.json"
            )
            path.write_text(doc.model_dump_json(indent=2), encoding="utf-8")

    def store_extractions(self, products: list[ExtractedProduct]) -> None:
        for product in products:
            path = self.root / "extracted" / f"{self._safe(product.product_name)}.json"
            path.write_text(product.model_dump_json(indent=2), encoding="utf-8")

    def store_ingestion_record(self, record: IngestionRecord) -> None:
        path = (
            self.root
            / "ingested"
            / f"{self._safe(record.oem)}_{self._safe(record.title or record.source_url)}.json"
        )
        path.write_text(
            json.dumps(
                {
                    "source_url": record.source_url,
                    "source_type": record.source_type,
                    "oem": record.oem,
                    "title": record.title,
                    "metadata": record.metadata,
                    "version": record.version,
                    "ingested_at": record.ingested_at.isoformat(),
                    "content_hash": record.content_hash,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    def store_report(self, report: AgentReport) -> None:
        path = self.root / "logs" / f"research_{report.researchId}.json"
        path.write_text(json.dumps(report.model_dump(mode="json"), indent=2), encoding="utf-8")

    def _safe(self, value: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_").lower()[:100]

```
