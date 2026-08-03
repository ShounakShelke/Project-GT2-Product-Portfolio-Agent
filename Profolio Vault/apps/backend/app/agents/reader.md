# reader.py

**Path:** `apps\backend\app\agents\reader.py`

## Imports
- `re`
- `os`
- `pathlib`
- `httpx`
- `bs4`
- `app.core.config`
- `app.schemas.research`
- `fitz`

## Classes
- `WebReader`
- `PDFReader`

## Functions
- `__init__`
- `_html_to_text`
- `_safe_name`
- `_pdf_to_text`

## Source Code
```python
import re
import os
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

try:
    import fitz
except ModuleNotFoundError:  # pragma: no cover - depends on optional runtime install
    fitz = None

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
                text = (
                    text
                    or f"Live fetch failed for {source.source_url}; no cached source text available."
                )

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
        text = source.seed_text or ""
        if self.settings.enable_live_fetch and not os.getenv("PYTEST_CURRENT_TEST"):
            try:
                async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
                    response = await client.get(source.source_url)
                    response.raise_for_status()
                    text = self._pdf_to_text(response.content) or text
            except Exception:
                text = (
                    text
                    or f"Live PDF fetch failed for {source.source_url}; no cached source text available."
                )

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

    def _pdf_to_text(self, content: bytes) -> str:
        if fitz is None:
            return ""
        with fitz.open(stream=content, filetype="pdf") as doc:
            return "\n".join(
                page.get_text("text").strip() for page in doc if page.get_text("text").strip()
            )

```
