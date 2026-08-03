import os
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from app.core.config import get_settings
from app.schemas.enums import SourceLevel, SourceType
from app.schemas.research import (
    CompetitiveBenchmark,
    DecisionSummary,
    DiscoveredSource,
    ExtractedProduct,
    ProcurementAssessment,
    RawDocument,
    ResponseStyle,
    RiskAssessment,
    SourceRef,
)


@dataclass(frozen=True)
class LiveSearchResult:
    source: DiscoveredSource


class LiveResearchService:
    def __init__(self) -> None:
        self.settings = get_settings()
        # Track websearch API usage
        self._websearch_stats = {
            "api_calls": 0,
            "pages_scraped": 0,
            "websites_visited": 0,
            "provider": ""
        }

    @property
    def enabled(self) -> bool:
        return self.settings.enable_live_fetch and not os.getenv("PYTEST_CURRENT_TEST")

    def get_websearch_stats(self) -> dict:
        """Return the current websearch API usage statistics."""
        return self._websearch_stats.copy()

    def reset_websearch_stats(self) -> None:
        """Reset websearch statistics for a new query."""
        self._websearch_stats = {
            "api_calls": 0,
            "pages_scraped": 0,
            "websites_visited": 0,
            "provider": ""
        }

    async def search(self, query: str, manufacturer: str | None = None) -> list[DiscoveredSource]:
        if not self.enabled:
            return []
        # Reset stats for new search
        self.reset_websearch_stats()
        results: dict[str, DiscoveredSource] = {}
        for source in await self._tavily_search(query, manufacturer):
            results[source.source_url] = source
        for source in await self._firecrawl_search(query, manufacturer):
            results.setdefault(source.source_url, source)
        # Update stats
        self._websearch_stats["pages_scraped"] = len(results)
        self._websearch_stats["websites_visited"] = len(results)
        return list(results.values())

    async def generate_answer(
        self,
        query: str,
        fallback_answer: str,
        documents: list[RawDocument],
        products: list[ExtractedProduct],
        sources: list[SourceRef],
        competitive_benchmarks: list[CompetitiveBenchmark] | None = None,
        procurement_assessments: list[ProcurementAssessment] | None = None,
        risk_assessments: list[RiskAssessment] | None = None,
        decision_summaries: list[DecisionSummary] | None = None,
        response_style: ResponseStyle | None = None,
    ) -> str | None:
        if not self.enabled:
            return None
        prompt = self._prompt(
            query,
            fallback_answer,
            documents,
            products,
            sources,
            competitive_benchmarks or [],
            procurement_assessments or [],
            risk_assessments or [],
            decision_summaries or [],
            response_style,
        )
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
        # Track API call
        self._websearch_stats["api_calls"] += 1
        self._websearch_stats["provider"] = "tavily"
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
                response = await client.post(
                    "https://api.tavily.com/search", json=payload, headers=headers
                )
                response.raise_for_status()
                rows = self._rows(self._safe_json(response))
        except Exception:
            return []
        return [
            self._source_from_result(
                row.get("url", ""),
                row.get("title", ""),
                row.get("content") or row.get("raw_content") or "",
                manufacturer,
            )
            for row in rows
            if row.get("url")
        ]

    async def _firecrawl_search(
        self, query: str, manufacturer: str | None
    ) -> list[DiscoveredSource]:
        if not self.settings.firecrawl_api_key:
            return []
        # Track API call
        self._websearch_stats["api_calls"] += 1
        if self._websearch_stats["provider"] == "tavily":
            self._websearch_stats["provider"] = "tavily+firecrawl"
        else:
            self._websearch_stats["provider"] = "firecrawl"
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
                response = await client.post(
                    "https://api.firecrawl.dev/v2/search", json=payload, headers=headers
                )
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
                response = await client.post(
                    url, params={"key": self.settings.gemini_api_key}, json=payload
                )
                response.raise_for_status()
                candidates = self._list_value(self._safe_json(response), "candidates")
                first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
                content = first.get("content", {}) if isinstance(first, dict) else {}
                parts = content.get("parts", []) if isinstance(content, dict) else []
                return (
                    "\n".join(
                        part.get("text", "") for part in parts if isinstance(part, dict)
                    ).strip()
                    or None
                )
        except Exception:
            return None

    async def _groq(self, prompt: str) -> str | None:
        if not self.settings.groq_api_key:
            return None
        payload = {
            "model": self.settings.groq_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are DRAF, a Commercial Vehicle Product Intelligence Platform. "
                        "Respond like a senior fleet consultant, procurement analyst, and "
                        "product strategist combined. Use structured markdown with sections. "
                        "Reason through evidence, do not just summarise facts."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 2400,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.groq_api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions", json=payload, headers=headers
                )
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
        competitive_benchmarks: list[CompetitiveBenchmark] | None = None,
        procurement_assessments: list[ProcurementAssessment] | None = None,
        risk_assessments: list[RiskAssessment] | None = None,
        decision_summaries: list[DecisionSummary] | None = None,
        response_style: ResponseStyle | None = None,
    ) -> str:
        # --- Product summary (extended with attributes) ---
        product_lines: list[str] = []
        for p in products[:12]:
            attrs = ", ".join(
                f"{k}: {v.value}"
                for k, v in p.attributes.items()
                if v.value and v.value != "REJECT"
            )
            product_lines.append(
                f"- {p.product_name} ({p.manufacturer}) | {p.category} | {p.vehicle_type}"
                + (f" | {attrs}" if attrs else "")
            )

        # --- Competitive intelligence block ---
        competitive_lines: list[str] = []
        for b in (competitive_benchmarks or [])[:6]:
            competitive_lines.append(
                f"  [{b.product}] Position: {b.marketPosition} | "
                f"Competitors: {', '.join(b.competitors)} | "
                f"Advantages: {'; '.join(b.advantages[:3])} | "
                f"Disadvantages: {'; '.join(b.disadvantages[:3])}"
            )

        # --- Procurement & risk intelligence block ---
        procurement_lines: list[str] = []
        risk_map = {r.entity: r for r in (risk_assessments or [])}
        for a in (procurement_assessments or [])[:8]:
            risk = risk_map.get(a.entity)
            risk_label = risk.overallRisk if risk else "Unknown"
            unresolved = ", ".join(risk.unresolvedFields) if risk else "None"
            procurement_lines.append(
                f"  [{a.entity}] Operational: {a.operationalFitScore}/100 | "
                f"Commercial: {a.commercialFitScore}/100 | "
                f"Scalability: {a.scalabilityScore}/100 | "
                f"Risk: {a.riskScore}/100 ({risk_label}) | "
                f"Unresolved fields: {unresolved or 'None'}"
            )

        # --- Decision synthesis block ---
        decision_lines: list[str] = []
        for d in (decision_summaries or [])[:8]:
            decision_lines.append(
                f"  [{d.entity}] Score: {d.decisionScore}/100 | Trust: {d.trustScore}/100 | "
                f"Blockers: {', '.join(d.blockers) or 'None'} | Rationale: {d.rationale[:300]}"
            )

        # --- Document context ---
        context = "\n\n".join(
            f"Source: {doc.metadata.get('title', doc.source_url)}\n{doc.raw_text[:1200]}"
            for doc in documents[:6]
        )

        default_format = (
            "Format your response using these exact markdown sections (include all that are relevant):\n"
            "  ### Executive Summary\n"
            "  ### Technical Analysis\n"
            "  ### Competitive Benchmark\n"
            "  ### Procurement Intelligence\n"
            "  ### Decision & Recommendation\n"
            "  ### Risk Flags\n"
        )
        format_block = response_style.system_instruction if response_style else default_format

        sections = [
            "You are DRAF — a Commercial Vehicle Product Intelligence Platform.",
            "Respond like: McKinsey Fleet Consultant + Procurement Analyst + Commercial Vehicle Strategist.",
            format_block,
            "\nDo NOT include URLs, source links, or a Sources section inside the answer.",
            "Do NOT invent numbers, prices, products, or claims not supported by the evidence below.",
            "",
            f"USER QUERY:\n{query}",
            "",
            "STRUCTURED PRODUCTS:\n" + ("\n".join(product_lines) or "None"),
            "",
            "COMPETITIVE INTELLIGENCE:\n" + ("\n".join(competitive_lines) or "None generated"),
            "",
            "PROCUREMENT & RISK INTELLIGENCE:\n"
            + ("\n".join(procurement_lines) or "None generated"),
            "",
            "DECISION SYNTHESIS:\n" + ("\n".join(decision_lines) or "None generated"),
            "",
            f"LOCAL STRUCTURED FALLBACK ANSWER:\n{fallback_answer}",
            "",
            f"LIVE SOURCE CONTEXT:\n{context or 'None'}",
        ]
        return "\n".join(sections)

    def _source_from_result(
        self, url: str, title: str, text: str, manufacturer: str | None
    ) -> DiscoveredSource:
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

    # Sections we always strip from LLM output (security / clutter)
    _STRIP_SECTIONS = ("### sources", "### conclusion", "### trustability")

    def _clean(self, answer: str) -> str:
        """
        Strip disallowed sections and URL lines from the LLM response while
        preserving the dynamic multi-section consultant-grade structure produced by
        the upgraded prompt. If no recognised ### heading is present the
        whole response is wrapped under ### Answer for backwards compatibility.
        """
        # Ensure at least one heading is present
        if "### " not in answer:
            answer = f"### Answer\n{answer}"

        blocks = [block.strip() for block in answer.split("\n\n") if block.strip()]
        kept: list[str] = []
        for block in blocks:
            # Drop entire blocks that open with a banned section heading.
            bl = block.lower()
            if any(bl.startswith(sec) for sec in self._STRIP_SECTIONS):
                continue
            # Strip individual lines that contain raw URLs or "Source:" labels.
            lines = [
                line
                for line in block.splitlines()
                if "http://" not in line.lower()
                and "https://" not in line.lower()
                and not line.lower().strip().startswith("source:")
            ]
            cleaned = "\n".join(lines).strip()
            if cleaned:
                kept.append(cleaned)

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
