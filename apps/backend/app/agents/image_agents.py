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
