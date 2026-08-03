# image_intelligence.py

**Path:** `apps\backend\app\services\image_intelligence.py`

## Imports
- `base64`
- `os`
- `re`
- `dataclasses`
- `io`
- `pathlib`
- `urllib.parse`
- `httpx`
- `PIL`
- `app.core.config`
- `app.schemas.research`

## Classes
- `ImageCandidate`
- `ImageIntelligenceService`

## Functions
- `__init__`
- `enabled`
- `parse_google_cse_images`
- `parse_tavily_images`
- `youtube_thumbnail`
- `reject_image_url`
- `valid_vehicle_image`
- `_candidate_from_url`
- `_dedupe`

## Source Code
```python
import base64
import os
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
from PIL import Image

from app.core.config import get_settings
from app.schemas.research import ExtractedProduct, ImageEvidence


REJECT_IMAGE_TERMS = ("logo", "icon", "banner", "advert", "thumbnail", "social", "favicon")
OEM_IMAGE_TERMS = ("official", "product", "brochure", "catalogue", "catalog", "media", "press")
COMMERCIAL_IMAGE_DOMAINS = ("trucks.cardekho.com", "truckjunction", "91trucks", "trucksbuses")


@dataclass(frozen=True)
class ImageCandidate:
    url: str
    source_tier: int
    source_label: str
    reason: str


class ImageIntelligenceService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def enabled(self) -> bool:
        return self.settings.enable_live_fetch and not os.getenv("PYTEST_CURRENT_TEST")

    async def find_image(
        self, product: ExtractedProduct, target: Path
    ) -> tuple[Path | None, ImageEvidence]:
        if not self.enabled():
            return None, ImageEvidence()

        try:
            async with httpx.AsyncClient(
                timeout=self.settings.live_provider_timeout, follow_redirects=True
            ) as client:
                for candidate in await self.candidates(product, client):
                    if self.reject_image_url(candidate.url):
                        continue
                    image = await self._download_image(client, candidate.url)
                    if image is None or not self.valid_vehicle_image(image):
                        continue
                    if not await self.validate_with_gemini(product, image, candidate):
                        continue
                    image.thumbnail((360, 240))
                    image.save(target, format="PNG")
                    return target, ImageEvidence(
                        url=candidate.url,
                        status="validated",
                        source_tier=candidate.source_tier,
                        source_label=candidate.source_label,
                        confidence=92 if candidate.source_tier == 1 else 84,
                        reason=candidate.reason,
                    )
        except Exception:
            return None, ImageEvidence(status="unavailable", reason="Image search failed")
        return None, ImageEvidence()

    async def candidates(
        self, product: ExtractedProduct, client: httpx.AsyncClient
    ) -> list[ImageCandidate]:
        candidates: list[ImageCandidate] = []
        candidates.extend(await self._google_cse_candidates(product, client))
        candidates.extend(await self._tavily_candidates(product, client))
        return self._dedupe(candidates)

    async def _google_cse_candidates(
        self, product: ExtractedProduct, client: httpx.AsyncClient
    ) -> list[ImageCandidate]:
        if not self.settings.google_cse_api_key or not self.settings.google_cse_id:
            return []
        queries = [
            f"{product.product_name} official product image",
            f"{product.product_name} brochure image",
            f"{product.manufacturer} {product.product_name} catalogue",
            f"{product.product_name} trucks.cardekho.com",
            f"{product.product_name} truckjunction",
        ]
        rows: list[ImageCandidate] = []
        for query in queries:
            response = await client.get(
                "https://www.googleapis.com/customsearch/v1",
                params={
                    "key": self.settings.google_cse_api_key,
                    "cx": self.settings.google_cse_id,
                    "q": query,
                    "searchType": "image",
                    "num": min(max(self.settings.image_search_result_limit, 1), 10),
                    "safe": "active",
                },
            )
            response.raise_for_status()
            for item in self.parse_google_cse_images(response.json()):
                rows.append(self._candidate_from_url(item, "Google CSE image search"))
        return rows

    async def _tavily_candidates(
        self, product: ExtractedProduct, client: httpx.AsyncClient
    ) -> list[ImageCandidate]:
        if not self.settings.tavily_api_key:
            return []
        queries = [
            f"{product.product_name} OEM product photo",
            f"{product.product_name} media center brochure",
            f"{product.product_name} official YouTube product video",
            f"{product.product_name} Cardekho Truck Junction image",
        ]
        rows: list[ImageCandidate] = []
        for query in queries:
            response = await client.post(
                "https://api.tavily.com/search",
                headers={"Authorization": f"Bearer {self.settings.tavily_api_key}"},
                json={
                    "query": query,
                    "search_depth": "advanced",
                    "include_images": True,
                    "max_results": self.settings.image_search_result_limit,
                },
            )
            response.raise_for_status()
            for url in self.parse_tavily_images(response.json()):
                rows.append(self._candidate_from_url(url, "Tavily image search"))
        return rows

    def parse_google_cse_images(self, payload: dict | list | str) -> list[str]:
        if not isinstance(payload, dict):
            return []
        urls: list[str] = []
        for item in payload.get("items", []):
            if not isinstance(item, dict):
                continue
            url = item.get("link")
            if isinstance(url, str):
                urls.append(url)
        return urls

    def parse_tavily_images(self, payload: dict | list | str) -> list[str]:
        urls: list[str] = []
        if isinstance(payload, dict):
            for item in payload.get("images", []):
                if isinstance(item, str):
                    urls.append(item)
                elif isinstance(item, dict):
                    url = item.get("url") or item.get("image_url")
                    if isinstance(url, str):
                        urls.append(url)
            rows = payload.get("results", [])
            if isinstance(rows, list):
                for row in rows:
                    if not isinstance(row, dict):
                        continue
                    thumbnail = self.youtube_thumbnail(str(row.get("url") or ""))
                    if thumbnail:
                        urls.append(thumbnail)
                    for key in ("image", "image_url", "thumbnail", "thumbnail_url"):
                        value = row.get(key)
                        if isinstance(value, str):
                            urls.append(value)
        elif isinstance(payload, list):
            for row in payload:
                if isinstance(row, dict):
                    value = row.get("image_url") or row.get("url")
                    if isinstance(value, str):
                        urls.append(value)
        return urls

    def youtube_thumbnail(self, value: str) -> str | None:
        parsed = urlparse(value)
        host = parsed.netloc.lower()
        video_id = ""
        if "youtu.be" in host:
            video_id = parsed.path.strip("/").split("/")[0]
        elif "youtube.com" in host:
            video_id = parse_qs(parsed.query).get("v", [""])[0]
        return f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg" if video_id else None

    def reject_image_url(self, image_url: str) -> bool:
        lowered = image_url.lower()
        return any(term in lowered for term in REJECT_IMAGE_TERMS)

    def valid_vehicle_image(self, image: Image.Image) -> bool:
        if image.width < 160 or image.height < 100:
            return False
        ratio = image.width / image.height
        return 0.8 <= ratio <= 3.4

    async def validate_with_gemini(
        self,
        product: ExtractedProduct,
        image: Image.Image,
        candidate: ImageCandidate,
    ) -> bool:
        if not self.settings.enable_gemini_vision_validation or not self.settings.gemini_api_key:
            return True
        buffer = BytesIO()
        image.save(buffer, format="JPEG")
        prompt = (
            "Validate whether this image is a product-specific commercial vehicle photo. "
            f"Expected vehicle/model: {product.product_name}. OEM: {product.manufacturer}. "
            "Reject logos, banners, category collages, generic company images, and mismatched models. "
            "Respond with only VALID or REJECT."
        )
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": "image/jpeg",
                                "data": base64.b64encode(buffer.getvalue()).decode("ascii"),
                            }
                        },
                    ]
                }
            ]
        }
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
        )
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    url, params={"key": self.settings.gemini_api_key}, json=payload
                )
                response.raise_for_status()
                text = str(response.json()).lower()
        except Exception:
            return False
        return "valid" in text and "reject" not in text

    async def _download_image(
        self, client: httpx.AsyncClient, image_url: str
    ) -> Image.Image | None:
        response = await client.get(image_url)
        response.raise_for_status()
        if not response.headers.get("content-type", "").startswith("image/"):
            return None
        return Image.open(BytesIO(response.content)).convert("RGB")

    def _candidate_from_url(self, url: str, reason: str) -> ImageCandidate:
        lowered = url.lower()
        if any(term in lowered for term in OEM_IMAGE_TERMS):
            return ImageCandidate(url, 1, "Official/media image candidate", reason)
        if any(domain in lowered for domain in COMMERCIAL_IMAGE_DOMAINS):
            return ImageCandidate(url, 3, "Commercial vehicle image candidate", reason)
        if "dealer" in lowered or "distributor" in lowered:
            return ImageCandidate(url, 4, "Dealer image candidate", reason)
        return ImageCandidate(url, 3, "Search image candidate", reason)

    def _dedupe(self, candidates: list[ImageCandidate]) -> list[ImageCandidate]:
        deduped: dict[str, ImageCandidate] = {}
        for candidate in candidates:
            key = re.sub(r"[?#].*$", "", candidate.url)
            current = deduped.get(key)
            if current is None or candidate.source_tier < current.source_tier:
                deduped[key] = candidate
        return sorted(deduped.values(), key=lambda item: (item.source_tier, item.url))

```
