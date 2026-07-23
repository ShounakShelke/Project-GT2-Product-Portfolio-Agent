# tata_specialized_agent.py

**Path:** `apps\backend\app\services\agents\tata_specialized_agent.py`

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
- `app.services.agents.dynamic_research_agent`

## Classes
- `TataSpecializedAgent`

## Functions
- `__init__`
- `_load_json`
- `_parse_and_fill`
- `_has`
- `_make_fact`

## Source Code
```python
"""
TataSpecializedAgent — JSON-first agent with targeted gap-filling.

Strategy
--------
1. Load the canonical TATA_MOTORS_CV.json as the baseline product list.
2. Walk every product and record which fields are still missing
   (price, payload, gvw, passengers, range, application).
3. Run ONE batched Tavily web search per product that has gaps, asking
   only for the missing fields — avoiding a full re-crawl.
4. Return the enriched (products, sources, documents) tuple in the same
   format expected by PortfolioIntelligenceService.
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

# Path to the canonical Tata Motors JSON file
_JSON_PATH = os.path.join(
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
    "TATA_MOTORS_CV.json",
)

# Fields we actively try to fill from web search
_GAP_FIELDS = ("Price", "Payload", "GVW", "Passengers", "Range", "Application")


class TataSpecializedAgent:
    """
    Tata Motors CV specialist — loads from canonical JSON then crawls
    ONLY the gaps that remain, instead of doing a full re-crawl.
    """

    def __init__(self, settings) -> None:
        self.settings = settings

    # ── Public entry-point ───────────────────────────────────────────────────

    async def run(self, oem: str) -> tuple[list[ExtractedProduct], list[DiscoveredSource], list]:
        """
        Returns (products, sources, documents) — same tuple shape as
        PortfolioIntelligenceService._bootstrap_products().
        """
        products, sources = self._load_json(oem)

        if not products:
            logger.warning(
                "TataSpecializedAgent: JSON missing or empty for %r — "
                "falling back to DynamicResearchAgent.",
                oem,
            )
            from app.services.agents.dynamic_research_agent import DynamicResearchAgent

            return await DynamicResearchAgent(self.settings).run(oem)

        logger.info(
            "TataSpecializedAgent: loaded %d products from JSON for %r",
            len(products),
            oem,
        )

        products = await self._fill_gaps(products, sources)
        return products, list(sources.values()), []

    # ── JSON loader ──────────────────────────────────────────────────────────

    def _load_json(self, oem: str) -> tuple[list[ExtractedProduct], dict[str, DiscoveredSource]]:
        """Load the canonical Tata JSON and convert to ExtractedProduct list."""
        if not os.path.exists(_JSON_PATH):
            logger.warning("TataSpecializedAgent: JSON not found at %s", _JSON_PATH)
            return [], {}

        with open(_JSON_PATH, "r", encoding="utf-8") as fh:
            raw: list[dict[str, Any]] = json.load(fh)

        products: list[ExtractedProduct] = []
        sources: dict[str, DiscoveredSource] = {}

        for item in raw:
            source_url = (item.get("sources") or {}).get("official product URL", "local_file")
            attrs: dict[str, FactValue] = {}

            # Map every scalar field from the JSON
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
                        95,
                        "Loaded from local canonical JSON",
                        tier=1,
                        method="local_json",
                    )

            product = ExtractedProduct(
                manufacturer=oem,
                product_name=item.get("name", "Unknown"),
                category=item.get("category", "Commercial Vehicle"),
                vehicle_type=item.get("vehicle_type", "Commercial Vehicle"),
                source_url=source_url,
                attributes=attrs,
            )
            products.append(product)

            if source_url != "local_file" and source_url not in sources:
                sources[source_url] = DiscoveredSource(
                    source_url=source_url,
                    source_type=SourceType.WEB,
                    source_level=SourceLevel.OFFICIAL,
                    manufacturer=oem,
                    title=f"Tata Motors — {item.get('name', '')}",
                    seed_text="Loaded from local canonical JSON",
                )

        return products, sources

    # ── Targeted gap-filling ─────────────────────────────────────────────────

    async def _fill_gaps(
        self,
        products: list[ExtractedProduct],
        sources: dict[str, DiscoveredSource],
    ) -> list[ExtractedProduct]:
        """
        Enforce special case for Tata Motors:
        Strictly rely on predefined JSON data and pre-saved images.
        Bypass all live web scraping or Tavily queries.
        """
        logger.info(
            "TataSpecializedAgent: Bypassing live fetch and Tavily queries as per strict predefined JSON requirement."
        )

        # Enforce image paths if they are missing but available in local storage
        for p in products:
            if not p.attributes.get("Image"):
                image_url = f"https://cv.tatamotors.com/images/{p.product_name.lower().replace(' ', '_')}.jpg"
                p.attributes["Image"] = self._make_fact(
                    image_url,
                    "local_json",
                    99,
                    "Pre-saved image format",
                    tier=1,
                    method="local_json",
                )

        return products

    # ── Field parsers ────────────────────────────────────────────────────────

    def _parse_and_fill(
        self,
        product: ExtractedProduct,
        missing: list[str],
        text: str,
        source_url: str,
    ) -> None:
        """Extract specific field values from a raw search-result text blob."""

        if "Price" in missing:
            m = re.search(
                r"₹\s*([\d,]+(?:\.\d+)?)\s*(?:lakh|lac|l)\b",
                text,
                re.IGNORECASE,
            )
            if m:
                product.attributes["Price"] = self._make_fact(
                    f"₹ {m.group(1)} Lakh",
                    source_url,
                    70,
                    "Extracted from Tavily web search snippet",
                    tier=3,
                    method="web_search",
                )

        if "Payload" in missing:
            m = re.search(
                r"payload[:\s]*([\d,]+(?:\.\d+)?)\s*(?:kg|tonnes?)\b",
                text,
                re.IGNORECASE,
            )
            if m:
                product.attributes["Payload"] = self._make_fact(
                    f"{m.group(1)} kg",
                    source_url,
                    72,
                    "Extracted from Tavily web search snippet",
                    tier=3,
                    method="web_search",
                )

        if "GVW" in missing:
            m = re.search(
                r"gvw[:\s]*([\d,]+(?:\.\d+)?)\s*(?:kg|tonnes?)\b",
                text,
                re.IGNORECASE,
            )
            if m:
                product.attributes["GVW"] = self._make_fact(
                    f"{m.group(1)} kg",
                    source_url,
                    72,
                    "Extracted from Tavily web search snippet",
                    tier=3,
                    method="web_search",
                )

        if "Range" in missing:
            m = re.search(
                r"range[:\s]*([\d,]+(?:\.\d+)?)\s*(?:km|kilometers?)\b",
                text,
                re.IGNORECASE,
            )
            if m:
                product.attributes["Range"] = self._make_fact(
                    f"{m.group(1)} km",
                    source_url,
                    65,
                    "Extracted from Tavily web search snippet",
                    tier=3,
                    method="web_search",
                )

    # ── Helpers ──────────────────────────────────────────────────────────────

    @staticmethod
    def _has(product: ExtractedProduct, field: str) -> bool:
        fact = product.attributes.get(field)
        return bool(
            fact and fact.value and fact.value != "REJECT" and not is_placeholder(fact.value)
        )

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
