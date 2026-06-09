import re
import os
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

from app.core.config import get_settings
from app.schemas.research import DiscoveredSource, RawDocument


class WebReader:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.raw_dir = Path(self.settings.storage_root) / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    async def read(self, source: DiscoveredSource) -> RawDocument:
        text = source.seed_text or ""
        if self.settings.enable_live_fetch and not os.getenv("PYTEST_CURRENT_TEST"):
            try:
                async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
                    response = await client.get(source.source_url)
                    response.raise_for_status()
                    text = self._html_to_text(response.text) or text
            except Exception:
                text = text or f"Live fetch failed for {source.source_url}; no cached source text available."

        filename = self._safe_name(source.title) + ".txt"
        path = self.raw_dir / filename
        path.write_text(text, encoding="utf-8")
        return RawDocument(
            source_url=source.source_url,
            raw_text=text,
            metadata={
                "title": source.title,
                "raw_path": str(path),
                "manufacturer": source.manufacturer,
                "source_type": source.source_type.value,
            },
        )

    def _html_to_text(self, html: str) -> str:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        return "\n".join(line.strip() for line in soup.get_text("\n").splitlines() if line.strip())

    def _safe_name(self, value: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_").lower()


class PDFReader(WebReader):
    async def read(self, source: DiscoveredSource) -> RawDocument:
        return await super().read(source)
