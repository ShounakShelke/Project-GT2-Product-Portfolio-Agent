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
                rows = response.json().get("results", [])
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
                data = response.json()
                rows = data.get("data", data.get("results", []))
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
                candidates = response.json().get("candidates", [])
                parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
                return "\n".join(part.get("text", "") for part in parts).strip() or None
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
                choices = response.json().get("choices", [])
                return choices[0].get("message", {}).get("content", "").strip() if choices else None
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
        source_lines = [f"- {source.title}: {source.url}" for source in sources[:12]]
        context = "\n\n".join(
            f"Source: {doc.metadata.get('title', doc.source_url)}\nURL: {doc.source_url}\n{doc.raw_text[:1400]}"
            for doc in documents[:8]
        )
        return (
            "Answer the user using only the supplied context. Format exactly with these markdown headings:\n"
            "### Answer\n### Conclusion\n### Sources\n\n"
            "The Answer can be paragraphs, bullets, tables, charts-as-markdown, or a combination as needed. "
            "The Conclusion must be short. The Sources section must list source titles and URLs used. "
            "Do not invent numbers, prices, products, or claims.\n\n"
            f"User query:\n{query}\n\n"
            f"Local structured fallback answer:\n{fallback_answer}\n\n"
            f"Structured products:\n{chr(10).join(product_lines) or 'None'}\n\n"
            f"Known sources:\n{chr(10).join(source_lines) or 'None'}\n\n"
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
        if "### Conclusion" not in answer:
            answer += "\n\n### Conclusion\nUse the listed sources for final verification."
        if "### Sources" not in answer:
            answer += "\n\n### Sources\nSee source links below."
        return answer.strip()
