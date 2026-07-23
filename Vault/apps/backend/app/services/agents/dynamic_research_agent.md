# dynamic_research_agent.py

**Path:** `apps\backend\app\services\agents\dynamic_research_agent.py`

## Imports
- `__future__`
- `json`
- `logging`
- `os`
- `re`
- `typing`
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.zero_placeholder_policy`
- `app.services.portfolio_intelligence`
- `httpx`
- `app.agents.reader`
- `app.agents.extraction`
- `app.agents.validation`
- `app.agents.query_router`

## Classes
- `DynamicResearchAgent`

## Functions
- `_oem_slug`
- `_is_official`
- `__init__`
- `_load_baseline_json`
- `_add_anchor_sources`
- `_merge`
- `_make_fact`

## Source Code
```python
"""
DynamicResearchAgent — Full-crawl agent for non-Tata OEMs.

Strategy
--------
1. Check if a pre-seeded JSON file exists for the OEM in
   data/sources/companies/<OEM_SLUG>.json — load it as a fast baseline.
2. Run tiered source discovery (OEM official site + Tavily + ICAT/ARAI anchors).
3. Crawl all discovered pages and PDFs with existing Web/PDF readers.
4. Run the extractor over crawled documents.
5. Merge crawled products with the JSON baseline (baseline takes precedence
   for already-known vehicles; newly discovered ones are appended).
6. Return (products, sources, documents) — same tuple shape as
   PortfolioIntelligenceService._bootstrap_products().
"""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Any

from app.schemas.enums import SourceLevel, SourceType
from app.schemas.research import DiscoveredSource, ExtractedProduct, FactValue, VerificationStatus
from app.services.zero_placeholder_policy import is_placeholder

logger = logging.getLogger(__name__)

# Where per-OEM baseline JSON files live
_COMPANIES_DIR = os.path.join(
    os.path.dirname(  # services/agents/
        os.path.dirname(  # services/
            os.path.dirname(  # app/
                os.path.dirname(__file__)
            )
        )
    ),  # backend/
    "data",
    "sources",
    "companies",
)


def _oem_slug(oem: str) -> str:
    """Convert OEM display name → filesystem-safe uppercase slug."""
    return re.sub(r"[^A-Z0-9]+", "_", oem.upper()).strip("_")


def _is_official(url: str, oem: str) -> bool:
    """Heuristic: URL counts as official if it contains the OEM's first word."""
    first_word = re.sub(r"[^a-z0-9]", "", oem.lower().split()[0])
    return bool(first_word) and first_word in url.lower()


class DynamicResearchAgent:
    """
    Full-pipeline research agent for all non-Tata OEMs.

    Falls back gracefully at every step so a missing API key or
    unreachable URL never crashes the whole pipeline.
    """

    def __init__(self, settings) -> None:
        self.settings = settings

    # ── Public entry-point ───────────────────────────────────────────────────

    async def run(self, oem: str) -> tuple[list[ExtractedProduct], list[DiscoveredSource], list]:
        """
        Returns (products, sources, documents).
        """
        # Step 1 — JSON baseline (fast, zero network cost)
        baseline_products, baseline_sources = self._load_baseline_json(oem)
        if baseline_products:
            logger.info(
                "DynamicResearchAgent: %d baseline products from JSON for %r",
                len(baseline_products),
                oem,
            )

        # Step 2 — Build source registry (official anchors + Tavily expansion)
        sources: dict[str, DiscoveredSource] = {s.source_url: s for s in baseline_sources}
        self._add_anchor_sources(oem, sources)
        await self._expand_via_tavily(oem, sources)

        # Step 3 — Crawl + extract from live sources
        crawled_products, documents = await self._crawl_and_extract(oem, sources)

        # Step 4 — Merge: baseline wins for known vehicles; crawl adds new ones
        merged = self._merge(baseline_products, crawled_products)
        return merged, list(sources.values()), documents

    # ── JSON baseline ────────────────────────────────────────────────────────

    def _load_baseline_json(
        self, oem: str
    ) -> tuple[list[ExtractedProduct], list[DiscoveredSource]]:
        slug = _oem_slug(oem)
        path = os.path.join(_COMPANIES_DIR, f"{slug}.json")
        if not os.path.exists(path):
            return [], []

        with open(path, "r", encoding="utf-8") as fh:
            raw: list[dict[str, Any]] = json.load(fh)

        products: list[ExtractedProduct] = []
        sources: list[DiscoveredSource] = []
        seen_urls: set[str] = set()

        for item in raw:
            source_url = (item.get("sources") or {}).get("official product URL", "local_file")
            attrs: dict[str, FactValue] = {}

            for json_key, attr_key in [
                ("price", "Price"),
                ("payload", "Payload"),
                ("gvw", "GVW"),
                ("passengers", "Passengers"),
                ("range", "Range"),
                ("application", "Application"),
            ]:
                val = item.get(json_key)
                if val and str(val).strip() and not is_placeholder(str(val)):
                    attrs[attr_key] = self._make_fact(
                        str(val),
                        source_url,
                        90,
                        "Loaded from local baseline JSON",
                        tier=1,
                        method="local_json",
                    )

            products.append(
                ExtractedProduct(
                    manufacturer=oem,
                    product_name=item.get("name", "Unknown"),
                    category=item.get("category", "Commercial Vehicle"),
                    vehicle_type=item.get("vehicle_type", "Commercial Vehicle"),
                    source_url=source_url,
                    attributes=attrs,
                )
            )

            if source_url != "local_file" and source_url not in seen_urls:
                seen_urls.add(source_url)
                sources.append(
                    DiscoveredSource(
                        source_url=source_url,
                        source_type=SourceType.WEB,
                        source_level=SourceLevel.OFFICIAL,
                        manufacturer=oem,
                        title=f"{oem} — {item.get('name', '')}",
                        seed_text="Loaded from local baseline JSON",
                    )
                )

        return products, sources

    # ── Source anchors ───────────────────────────────────────────────────────

    def _add_anchor_sources(
        self,
        oem: str,
        sources: dict[str, DiscoveredSource],
    ) -> None:
        """Add fixed government + commercial anchor sources."""
        # Import constants from portfolio_intelligence to stay DRY
        from app.services.portfolio_intelligence import (
            GOVERNMENT_SOURCES,
            COMMERCIAL_SOURCES,
        )

        for title, url, text in GOVERNMENT_SOURCES:
            sources.setdefault(
                url,
                DiscoveredSource(
                    source_url=url,
                    source_type=SourceType.WEB,
                    source_level=SourceLevel.SECONDARY,
                    manufacturer=oem,
                    title=title,
                    seed_text=text,
                ),
            )
        for title, url, text in COMMERCIAL_SOURCES:
            sources.setdefault(
                url,
                DiscoveredSource(
                    source_url=url,
                    source_type=SourceType.WEB,
                    source_level=SourceLevel.SECONDARY,
                    manufacturer=oem,
                    title=title,
                    seed_text=f"{text}. Target: {oem} specs, prices, payload, GVW.",
                ),
            )

    # ── Tavily expansion ─────────────────────────────────────────────────────

    async def _expand_via_tavily(
        self,
        oem: str,
        sources: dict[str, DiscoveredSource],
    ) -> None:
        """Discover additional pages via Tavily and add to the source dict."""
        if not self.settings.enable_live_fetch or not self.settings.tavily_api_key:
            return

        import httpx

        queries = [
            f"{oem} commercial vehicles official website product catalogue",
            f"{oem} trucks buses specifications price payload GVW brochure",
            f"{oem} commercial vehicles upcoming models launch 2024 2025",
        ]

        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                for query in queries:
                    resp = await client.post(
                        "https://api.tavily.com/search",
                        headers={"Authorization": f"Bearer {self.settings.tavily_api_key}"},
                        json={
                            "query": query,
                            "search_depth": "basic",
                            "max_results": 5,
                        },
                    )
                    resp.raise_for_status()
                    for row in resp.json().get("results", []):
                        url = row.get("url")
                        if not url or url in sources:
                            continue
                        sources[url] = DiscoveredSource(
                            source_url=url,
                            source_type=(
                                SourceType.PDF if url.lower().endswith(".pdf") else SourceType.WEB
                            ),
                            source_level=(
                                SourceLevel.OFFICIAL
                                if _is_official(url, oem)
                                else SourceLevel.SECONDARY
                            ),
                            manufacturer=oem,
                            title=row.get("title", f"{oem} Source"),
                            seed_text=(row.get("content") or "")[:500],
                        )
        except Exception as exc:
            logger.debug("DynamicResearchAgent Tavily expansion failed for %r: %s", oem, exc)

    # ── Crawl + extract ──────────────────────────────────────────────────────

    async def _crawl_and_extract(
        self,
        oem: str,
        sources: dict[str, DiscoveredSource],
    ) -> tuple[list[ExtractedProduct], list]:
        """Read every source and run the extractor over the documents."""
        from app.agents.reader import PDFReader, WebReader
        from app.agents.extraction import ExtractionAgent
        from app.agents.validation import FactValidator
        from app.agents.query_router import QueryRouter

        plan = QueryRouter().classify(f"Analyze {oem} commercial vehicle portfolio")
        documents = []
        for source in list(sources.values()):
            try:
                reader = PDFReader() if source.source_type == SourceType.PDF else WebReader()
                doc = await reader.read(source)
                documents.append(doc)
            except Exception as exc:
                logger.debug(
                    "DynamicResearchAgent: read failed for %s — %s",
                    source.source_url,
                    exc,
                )

        try:
            products = await ExtractionAgent().extract(plan, documents)
            products = FactValidator().validate(products)
        except Exception as exc:
            logger.warning("DynamicResearchAgent: extraction failed for %r — %s", oem, exc)
            products = []

        return products, documents

    # ── Merge helper ─────────────────────────────────────────────────────────

    @staticmethod
    def _merge(
        baseline: list[ExtractedProduct],
        crawled: list[ExtractedProduct],
    ) -> list[ExtractedProduct]:
        """
        Baseline vehicles keep their data; newly discovered vehicles from the
        crawl are appended to the list.
        """
        known = {p.product_name.lower().strip() for p in baseline}
        for cp in crawled:
            if cp.product_name.lower().strip() not in known:
                baseline.append(cp)
                known.add(cp.product_name.lower().strip())
        return baseline

    # ── Fact factory ─────────────────────────────────────────────────────────

    @staticmethod
    def _make_fact(
        value: str,
        source: str,
        weight: int,
        evidence: str,
        *,
        tier: int,
        method: str,
    ) -> FactValue:
        return FactValue(
            value=value,
            source=source,
            evidence_weight=weight,
            evidence_text=evidence,
            verification_status=(
                VerificationStatus.VERIFIED if tier <= 2 else VerificationStatus.INFERRED
            ),
            source_tier=tier,
            recovery_method=method,
        )

```
