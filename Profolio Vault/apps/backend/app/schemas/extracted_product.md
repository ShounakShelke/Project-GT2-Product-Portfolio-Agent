# extracted_product.py

**Path:** `apps\backend\app\schemas\extracted_product.py`

## Imports
- `__future__`
- `dataclasses`
- `app.schemas.enums`

## Classes
- `ExtractedAttribute`
- `ExtractedProduct`

## Functions

## Source Code
```python
from __future__ import annotations

from dataclasses import dataclass, field

from app.schemas.enums import VerificationStatus


@dataclass(frozen=True)
class ExtractedAttribute:
    value: str | None = None
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    evidence_weight: int = 0
    source: str | None = None


@dataclass(frozen=True)
class ExtractedProduct:
    manufacturer: str
    product_name: str
    product_url: str = ""
    source_url: str = ""

    category: str | None = None
    use_cases: list[str] = field(default_factory=list)
    attributes: dict[str, ExtractedAttribute] = field(default_factory=dict)
    extraction_evidence_weight: int = 0

```
