# framework.py

**Path:** `apps\backend\app\ingestion\framework.py`

## Imports
- `dataclasses`
- `datetime`
- `hashlib`
- `app.schemas.research`

## Classes
- `IngestionRecord`
- `ParsedBlock`
- `RetrievalUnitRecord`
- `ChangeDetectionRecord`
- `IngestionFramework`

## Functions
- `content_hash`
- `from_documents`
- `parsed_blocks`
- `retrieval_units`
- `detect_change`

## Source Code
```python
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256

from app.schemas.research import RawDocument


@dataclass(frozen=True)
class IngestionRecord:
    source_url: str
    source_type: str
    oem: str
    title: str
    raw_text: str
    metadata: dict[str, str] = field(default_factory=dict)
    version: int = 1
    ingested_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def content_hash(self) -> str:
        return sha256(self.raw_text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ParsedBlock:
    source_url: str
    block_type: str
    text: str
    page_number: int | None = None
    table_json: str | None = None


@dataclass(frozen=True)
class RetrievalUnitRecord:
    source_url: str
    oem: str
    entity_name: str | None
    retrieval_text: str
    sparse_terms: str


@dataclass(frozen=True)
class ChangeDetectionRecord:
    source_url: str
    previous_hash: str | None
    current_hash: str
    change_type: str
    detected_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class IngestionFramework:
    """Creates traceable ingestion records from reader output.

    The current app stores these records locally through StorageService and DB
    models. Future scheduled crawlers can reuse the same contract.
    """

    def from_documents(self, documents: list[RawDocument]) -> list[IngestionRecord]:
        records: list[IngestionRecord] = []
        for doc in documents:
            records.append(
                IngestionRecord(
                    source_url=doc.source_url,
                    source_type=str(doc.metadata.get("source_type", "Web")),
                    oem=str(doc.metadata.get("manufacturer", "")),
                    title=str(doc.metadata.get("title", "")),
                    raw_text=doc.raw_text,
                    metadata={str(k): str(v) for k, v in doc.metadata.items()},
                )
            )
        return records

    def parsed_blocks(self, records: list[IngestionRecord]) -> list[ParsedBlock]:
        blocks: list[ParsedBlock] = []
        for record in records:
            chunks = [chunk.strip() for chunk in record.raw_text.split("\n\n") if chunk.strip()]
            if not chunks and record.raw_text.strip():
                chunks = [record.raw_text.strip()]
            for chunk in chunks:
                block_type = "table" if "|" in chunk or "\t" in chunk else "text"
                blocks.append(
                    ParsedBlock(source_url=record.source_url, block_type=block_type, text=chunk)
                )
        return blocks

    def retrieval_units(self, records: list[IngestionRecord]) -> list[RetrievalUnitRecord]:
        units: list[RetrievalUnitRecord] = []
        for record in records:
            text = " ".join(record.raw_text.split())
            if not text:
                continue
            sparse_terms = " ".join(
                token
                for token in text.replace("/", " ").replace("-", " ").split()
                if any(char.isdigit() for char in token) or len(token) > 3
            )
            units.append(
                RetrievalUnitRecord(
                    source_url=record.source_url,
                    oem=record.oem,
                    entity_name=record.metadata.get("product_hint") or record.title or None,
                    retrieval_text=text[:4000],
                    sparse_terms=sparse_terms[:1200],
                )
            )
        return units

    def detect_change(
        self, record: IngestionRecord, previous_hash: str | None
    ) -> ChangeDetectionRecord:
        current = record.content_hash
        if previous_hash is None:
            change_type = "new_source"
        elif previous_hash == current:
            change_type = "unchanged"
        else:
            change_type = "modified_source"
        return ChangeDetectionRecord(
            source_url=record.source_url,
            previous_hash=previous_hash,
            current_hash=current,
            change_type=change_type,
        )

```
