# oem_discovery_agent.py

**Path:** `apps\backend\app\agents\oem_discovery_agent.py`

## Imports
- `collections`
- `dataclasses`
- `datetime`
- `urllib.parse`
- `httpx`
- `bs4`
- `app.services.oem_coverage`
- `app.services.oem_registry`

## Classes
- `DiscoveredUrl`
- `OemDiscoveryAgent`

## Functions
- `__init__`
- `registry_discovery_plan`
- `_seed_urls`
- `_extract_links`
- `_inside_domains`
- `_looks_relevant`

## Source Code
```python
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.services.oem_coverage import OemCoverageService
from app.services.oem_registry import OemProfile


DISCOVERY_TERMS = (
    "product",
    "vehicle",
    "truck",
    "electric",
    "brochure",
    "download",
    "catalog",
    "spec",
    "press",
    "media",
    "news",
)


@dataclass(frozen=True)
class DiscoveredUrl:
    oem: str
    url: str
    sourceType: str
    depth: int
    discoveredAt: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class OemDiscoveryAgent:
    """Discovers official OEM pages and PDFs within domain boundaries."""

    def __init__(self, timeout: float = 8.0) -> None:
        self.timeout = timeout
        self.coverage = OemCoverageService()

    def registry_discovery_plan(self) -> list[dict]:
        return self.coverage.discovery_plan()

    async def crawl(
        self, profile: OemProfile, max_depth: int = 2, max_pages: int = 40
    ) -> list[DiscoveredUrl]:
        seeds = self._seed_urls(profile)
        allowed_domains = {domain.lower().removeprefix("www.") for domain in profile.domains}
        queue = deque((seed, 0) for seed in seeds)
        seen: set[str] = set()
        discovered: list[DiscoveredUrl] = []

        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            while queue and len(seen) < max_pages:
                url, depth = queue.popleft()
                if (
                    url in seen
                    or depth > max_depth
                    or not self._inside_domains(url, allowed_domains)
                ):
                    continue
                seen.add(url)
                source_type = "PDF" if urlparse(url).path.lower().endswith(".pdf") else "Web"
                discovered.append(
                    DiscoveredUrl(oem=profile.name, url=url, sourceType=source_type, depth=depth)
                )
                if source_type == "PDF":
                    continue
                try:
                    response = await client.get(url)
                    response.raise_for_status()
                except httpx.HTTPError:
                    continue
                for link in self._extract_links(url, response.text):
                    if (
                        link not in seen
                        and self._looks_relevant(link)
                        and self._inside_domains(link, allowed_domains)
                    ):
                        queue.append((link, depth + 1))
        return discovered

    def _seed_urls(self, profile: OemProfile) -> list[str]:
        urls: list[str] = []
        for domain in profile.domains:
            base = f"https://{domain.strip('/')}"
            urls.extend(
                [base, f"{base}/products", f"{base}/vehicles", f"{base}/downloads", f"{base}/media"]
            )
        return urls

    def _extract_links(self, base_url: str, html: str) -> list[str]:
        soup = BeautifulSoup(html, "html.parser")
        links: list[str] = []
        for tag in soup.find_all("a", href=True):
            href = str(tag["href"]).strip()
            if not href or href.startswith(("mailto:", "tel:", "javascript:")):
                continue
            links.append(urljoin(base_url, href).split("#")[0])
        return links

    def _inside_domains(self, url: str, allowed_domains: set[str]) -> bool:
        host = urlparse(url).hostname or ""
        host = host.lower().removeprefix("www.")
        return any(host == domain or host.endswith(f".{domain}") for domain in allowed_domains)

    def _looks_relevant(self, url: str) -> bool:
        lowered = url.lower()
        return lowered.endswith(".pdf") or any(term in lowered for term in DISCOVERY_TERMS)

```
