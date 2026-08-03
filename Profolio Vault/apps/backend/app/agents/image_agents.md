# image_agents.py

**Path:** `apps\backend\app\agents\image_agents.py`

## Imports
- `pathlib`
- `app.schemas.research`
- `app.services.image_intelligence`

## Classes
- `ImageDiscoveryAgent`
- `ImageValidationAgent`

## Functions
- `__init__`
- `__init__`

## Source Code
```python
from pathlib import Path

from app.schemas.research import ExtractedProduct, ImageEvidence
from app.services.image_intelligence import ImageCandidate, ImageIntelligenceService


class ImageDiscoveryAgent:
    def __init__(self) -> None:
        self.service = ImageIntelligenceService()

    async def discover(
        self, product: ExtractedProduct, target: Path
    ) -> tuple[Path | None, ImageEvidence]:
        return await self.service.find_image(product, target)


class ImageValidationAgent:
    def __init__(self) -> None:
        self.service = ImageIntelligenceService()

    async def validate(
        self, product: ExtractedProduct, candidate: ImageCandidate, target: Path
    ) -> tuple[Path | None, ImageEvidence]:
        return await self.service.find_image(product, target)

```
