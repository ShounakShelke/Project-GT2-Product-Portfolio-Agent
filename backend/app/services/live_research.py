import os
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from app.core.config import get_settings
from app.schemas.enums import SourceLevel, SourceType
from app.schemas.research import DiscoveredSource, ExtractedProduct, RawDocument, SourceRef


@dataclass(frozen=True)
class LiveSearchResult:
    source: DiscoveredSource


class LiveResearchService:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def enabled(self) -> bool:
        return self.settings.enable_live_fetch and not os.getenv("PYTEST_CURRENT_TEST")

    async def search(self, query: str, manufacturer: str | None = None) -> list[DiscoveredSource]:
        if not self.enabled:
            return []
        results: dict[str, DiscoveredSource] = {}
        for source in await self._tavily_search(query, manufacturer):
            results[source.source_url] = source
        for source in await self._firecrawl_search(query, manufacturer):
            results.setdefault(source.source_url, source)
        return list(results.values())

    async def generate_answer(
        self,
        query: str,
        fallback_answer: str,
        documents: list[RawDocument],
        products: list[ExtractedProduct],
        sources: list[SourceRef],
    ) -> str | None:
        if not self.enabled:
            return None
        prompt = self._prompt(query, fallback_answer, documents, products, sources)
        answer = await self._gemini(prompt)
        if answer:
            return self._clean(answer)
        answer = await self._groq(prompt)
        if answer:
            return self._clean(answer)
        return None

    async def _tavily_search(self, query: str, manufacturer: str | None) -> list[DiscoveredSource]:
        if not self.settings.tavily_api_key:
            return []
        payload = {
            "query": self._query(query, manufacturer),
            "search_depth": "basic",
            "include_answer": False,
            "include_raw_content": "text",
            "max_results": 5,
        }
        headers = {"Authorization": f"Bearer {self.settings.tavily_api_key}"}
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post("https://api.tavily.com/search", json=payload, headers=headers)
                response.raise_for_status()
                rows = self._rows(self._safe_json(response))
        except Exception:
            return []
        return [
            self._source_from_result(row.get("url", ""), row.get("title", ""), row.get("content") or row.get("raw_content") or "", manufacturer)
            for row in rows
            if row.get("url")
        ]

    async def _firecrawl_search(self, query: str, manufacturer: str | None) -> list[DiscoveredSource]:
        if not self.settings.firecrawl_api_key:
            return []
        payload = {
            "query": self._query(query, manufacturer),
            "limit": 5,
            "scrapeOptions": {"formats": ["markdown"]},
        }
        headers = {
            "Authorization": f"Bearer {self.settings.firecrawl_api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post("https://api.firecrawl.dev/v2/search", json=payload, headers=headers)
                response.raise_for_status()
                rows = self._rows(self._safe_json(response))
        except Exception:
            return []
        return [
            self._source_from_result(
                row.get("url", ""),
                row.get("title", ""),
                row.get("markdown") or row.get("description") or row.get("content") or "",
                manufacturer,
            )
            for row in rows
            if row.get("url")
        ]

    async def _gemini(self, prompt: str) -> str | None:
        if not self.settings.gemini_api_key:
            return None
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
        )
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(url, params={"key": self.settings.gemini_api_key}, json=payload)
                response.raise_for_status()
                candidates = self._list_value(self._safe_json(response), "candidates")
                first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
                content = first.get("content", {}) if isinstance(first, dict) else {}
                parts = content.get("parts", []) if isinstance(content, dict) else []
                return "\n".join(part.get("text", "") for part in parts if isinstance(part, dict)).strip() or None
        except Exception:
            return None

    async def _groq(self, prompt: str) -> str | None:
        if not self.settings.groq_api_key:
            return None
        payload = {
            "model": self.settings.groq_model,
            "messages": [
                {"role": "system", "content": "You write concise, source-grounded commercial vehicle research answers."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 1200,
        }
        headers = {"Authorization": f"Bearer {self.settings.groq_api_key}", "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post("https://api.groq.com/openai/v1/chat/completions", json=payload, headers=headers)
                response.raise_for_status()
                choices = self._list_value(self._safe_json(response), "choices")
                first = choices[0] if choices and isinstance(choices[0], dict) else {}
                message = first.get("message", {}) if isinstance(first, dict) else {}
                content = message.get("content", "") if isinstance(message, dict) else ""
                return content.strip() if isinstance(content, str) and content.strip() else None
        except Exception:
            return None

    def _prompt(
        self,
        query: str,
        fallback_answer: str,
        documents: list[RawDocument],
        products: list[ExtractedProduct],
        sources: list[SourceRef],
    ) -> str:
        product_lines = [
            f"- {product.product_name} ({product.manufacturer}): {product.category}; {product.vehicle_type}"
            for product in products[:12]
        ]
        context = "\n\n".join(
            f"Source: {doc.metadata.get('title', doc.source_url)}\nURL: {doc.source_url}\n{doc.raw_text[:1400]}"
            for doc in documents[:8]
        )
        return (
            "Answer like a professional commercial-vehicle deep research analyst. "
            "Use natural business language, synthesize the evidence, and avoid OCR-like dumps. "
            "Format exactly with these markdown headings only:\n"
            "### Answer\n### Trustability\n\n"
            "Do not include source URLs, source metadata, references, or a Sources section inside the answer. "
            "Sources are rendered separately by the application. Do not invent numbers, prices, products, or claims.\n\n"
            f"User query:\n{query}\n\n"
            f"Local structured fallback answer:\n{fallback_answer}\n\n"
            f"Structured products:\n{chr(10).join(product_lines) or 'None'}\n\n"
            f"Live/source context:\n{context or 'None'}"
        )

    def _source_from_result(self, url: str, title: str, text: str, manufacturer: str | None) -> DiscoveredSource:
        parsed = urlparse(url)
        label = title or parsed.netloc or url
        source_type = SourceType.PDF if parsed.path.lower().endswith(".pdf") else SourceType.WEB
        return DiscoveredSource(
            source_url=url,
            source_type=source_type,
            source_level=SourceLevel.SECONDARY,
            manufacturer=manufacturer or "Live Web",
            title=label,
            seed_text=text or f"Live web result for {label}",
        )

    def _query(self, query: str, manufacturer: str | None) -> str:
        parts = [query, "commercial vehicle product specifications official sources"]
        if manufacturer:
            parts.insert(0, manufacturer)
        return " ".join(parts)

    def _clean(self, answer: str) -> str:
        if "### Answer" not in answer:
            answer = f"### Answer\n{answer}"
        blocks = [block.strip() for block in answer.split("\n\n") if block.strip()]
        kept = [block for block in blocks if not block.lower().startswith(("### sources", "### conclusion"))]
        cleaned_blocks = []
        for block in kept:
            lines = [
                line
                for line in block.splitlines()
                if "http://" not in line.lower()
                and "https://" not in line.lower()
                and not line.lower().strip().startswith("source:")
            ]
            if "\n".join(lines).strip():
                cleaned_blocks.append("\n".join(lines).strip())
        kept = cleaned_blocks
        if not any(block.lower().startswith("### trustability") for block in kept):
            kept.append("### Trustability\nTRUSTED")
        return "\n\n".join(kept).strip()

    def _safe_json(self, response) -> dict | list | str:
        try:
            data = response.json()
        except Exception:
            return ""
        if isinstance(data, (dict, list, str)):
            return data
        return ""

    def _list_value(self, data, key: str) -> list:
        if isinstance(data, dict):
            value = data.get(key, [])
            return value if isinstance(value, list) else []
        return []

    def _rows(self, data) -> list[dict]:
        if isinstance(data, dict):
            for key in ("results", "data", "items"):
                value = data.get(key)
                if isinstance(value, list):
                    return [row for row in value if isinstance(row, dict)]
            return [data] if data.get("url") else []
        if isinstance(data, list):
            return [row for row in data if isinstance(row, dict)]
        return []
