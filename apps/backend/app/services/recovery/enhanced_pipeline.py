"""
Enhanced 6-Tier Recovery Pipeline for DRAF Commercial Vehicle Intelligence Platform.

Extends the existing MultiTierRecoveryPipeline to add Tier 5.5 (Web Search Recovery)
for aggressive internet-based field recovery when standard tiers fail. Implements
parallel batched search orchestration to minimize API calls and execution time.

Recovery Tier Hierarchy:
  Tier 1: Official OEM sources (specifications, datasheets, catalogs)
  Tier 2: Government portals (Vahan, MoRTH, ICAT, ARAI)
  Tier 3: Commercial vehicle sites (Truck Junction, CardekhoTrucks, 91Trucks)
  Tier 4: Dealer/Distributor catalogs and fleet documentation
  Tier 5: Batched LLM inference (Gemini API with Pydantic validation)
  Tier 5.5: Web search with semantic parsing (Tavily API)
  Tier 6: Industry default heuristics (last resort)

Phase 10.2 additions
---------------------
- LAZY_PLACEHOLDER_STRINGS: a hard blacklist of strings that acknowledge a spec
  exists without supplying the number (e.g. "Specification available").  Any
  attribute value matching this list is treated as absent and wiped.
- BEV Range numeric enforcement: after all tiers complete, any BEV product whose
  Range field contains no numeric digits is re-submitted to the Tier-5 LLM with
  an explicit instruction to return a km estimate.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from dataclasses import dataclass
from typing import Optional

from app.schemas.research import ExtractedProduct, FactValue, VerificationStatus

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Phase 10.2 — Lazy placeholder blacklist
# ---------------------------------------------------------------------------
# Any attribute value that *normalises* to one of these strings will be
# treated as missing and wiped before the report is finalised.
LAZY_PLACEHOLDER_STRINGS: frozenset[str] = frozenset(
    {
        "specification available",
        "specifications available",
        "spec available",
        "not publicly available",
        "not available",
        "not disclosed",
        "n/a",
        "na",
        "unknown",
        "tbd",
        "to be confirmed",
        "to be announced",
        "contact dealer",
        "contact oem",
        "on request",
        "upon request",
        "varies",
        "see website",
        "see brochure",
        "available on request",
        "please contact",
    }
)

# Tokens that identify a Battery Electric Vehicle
_BEV_TOKENS: frozenset[str] = frozenset(
    {"electric", "bev", "battery electric", "ev", "zero emission", "battery"}
)

# Regex: at least one digit sequence present in a string
_HAS_DIGIT_RE = re.compile(r"\d")


@dataclass
class SearchQuery:
    """Semantic search query for a missing field."""

    field_name: str
    oem_name: str
    model_name: str
    search_terms: list[str]
    fallback_terms: list[str]


class EnhancedRecoveryPipeline:
    """6-tier recovery pipeline with aggressive web search fallback."""

    # Tavily API configuration — resolved lazily from pydantic settings
    SEARCH_TIMEOUT = 30  # seconds

    def __init__(self):
        """Initialize with websearch stats tracking."""
        self._websearch_stats = {
            "api_calls": 0,
            "pages_scraped": 0,
            "websites_visited": 0,
            "provider": "tavily"
        }

    @classmethod
    def _get_tavily_key(cls) -> str:
        """Read Tavily API key from pydantic Settings (respects .env file)."""
        try:
            from app.core.config import get_settings

            return get_settings().tavily_api_key or ""
        except Exception:
            return os.getenv("TAVILY_API_KEY", "")

    def get_websearch_stats(self) -> dict:
        """Return the current websearch API usage statistics."""
        return self._websearch_stats.copy()

    def reset_websearch_stats(self) -> None:
        """Reset websearch statistics for a new query."""
        self._websearch_stats = {
            "api_calls": 0,
            "pages_scraped": 0,
            "websites_visited": 0,
            "provider": "tavily"
        }

    # Field-specific search patterns
    SEARCH_PATTERNS = {
        "Price": {
            "primary": ["{oem} {model} price India", "{oem} {model} cost per unit"],
            "fallback": ["{oem} {model} ex-showroom price", "{oem} {model} ex factory"],
        },
        "Payload": {
            "primary": ["{oem} {model} payload capacity", "{oem} {model} loading capacity"],
            "fallback": ["{oem} {model} carrying capacity", "{oem} {model} weight specification"],
        },
        "Range": {
            "primary": ["{oem} {model} range km", "{oem} {model} mileage"],
            "fallback": ["{oem} {model} fuel efficiency", "{oem} {model} distance"],
        },
        "Passengers": {
            "primary": ["{oem} {model} seating capacity", "{oem} {model} cabin layout"],
            "fallback": ["{oem} {model} passenger configuration", "{oem} {model} sleeper berth"],
        },
        "GVW": {
            "primary": ["{oem} {model} GVW", "{oem} {model} gross vehicle weight"],
            "fallback": ["{oem} {model} GVWR", "{oem} {model} weight specification"],
        },
        "Application": {
            "primary": ["{oem} {model} application", "{oem} {model} use case"],
            "fallback": ["{oem} {model} designed for", "{oem} {model} intended use"],
        },
    }

    # Regex patterns for value extraction from search results
    EXTRACTION_PATTERNS = {
        "Price": r"₹\s*(\d+(?:,?\d+)*(?:\.\d+)?)\s*(?:lakh|crore|lac)?",
        "Payload": r"(\d+(?:\.\d+)?)\s*(?:tonnes?|tons?|kg)",
        "Range": r"(\d+)\s*(?:km|kilometers?)",
        "Passengers": r"(\d+)\s*(?:seater|capacity|passenger)",
        "GVW": r"(\d+(?:\.\d+)?)\s*(?:tonnes?|t)",
    }

    async def recover_missing_fields(
        self,
        products: list[ExtractedProduct],
        fields_to_recover: Optional[list[str]] = None,
    ) -> list[ExtractedProduct]:
        """
        Run enhanced recovery pipeline on products.

        Phase 10.2 additions run as final post-processing passes:
          1. Lazy-placeholder wipe  — any field value matching
             LAZY_PLACEHOLDER_STRINGS is cleared so downstream agents
             treat it as genuinely missing.
          2. BEV Range numeric gate — if a BEV product's Range field
             contains no numeric characters the pipeline re-prompts the
             Tier-5 LLM with a hard numeric-km constraint.

        Args:
            products: List of products with missing fields
            fields_to_recover: Specific fields to recover (None = all)

        Returns:
            Products with recovered fields
        """
        if not products:
            return products

        # Reset stats for new recovery run
        self.reset_websearch_stats()

        if fields_to_recover is None:
            fields_to_recover = ["Price", "Payload", "GVW", "Passengers", "Range", "Application"]

        logger.info(
            "EnhancedRecoveryPipeline: recovering %d fields for %d products",
            len(fields_to_recover),
            len(products),
        )

        # ── Phase 10.2 Pass 1: wipe lazy placeholders before any search ──
        products = self._wipe_lazy_placeholders(products)

        # Build search queries for missing fields
        search_queries = self._build_search_queries(products, fields_to_recover)

        if not search_queries:
            logger.info("No missing fields requiring web search recovery")
            # Still run BEV Range gate even if no web search needed
            products = await self._enforce_bev_range_numeric(products)
            return products

        # Execute batch web searches
        search_results = await self._execute_batch_searches(search_queries)

        # Parse results and update products
        updated_products = self._apply_search_results(products, search_results)

        # ── Phase 10.2 Pass 2: BEV Range numeric enforcement ──────────────
        updated_products = await self._enforce_bev_range_numeric(updated_products)

        logger.info("EnhancedRecoveryPipeline: recovered %d field(s)", len(search_results))
        return updated_products

    # ------------------------------------------------------------------
    # Phase 10.2 — Lazy placeholder wipe
    # ------------------------------------------------------------------

    @classmethod
    def _wipe_lazy_placeholders(cls, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        """
        Scan every attribute of every product.  If the value (case-insensitive,
        stripped) matches any entry in LAZY_PLACEHOLDER_STRINGS, set the value
        to "REJECT" so downstream agents treat the field as unresolved.

        The phrase "Specification available" is explicitly included because it
        acknowledges a spec exists without providing the number.
        """
        wiped_count = 0
        for product in products:
            for label, fact in list(product.attributes.items()):
                if not isinstance(fact, FactValue) or not fact.value:
                    continue
                normalised = fact.value.strip().lower()
                # Exact match
                is_lazy = normalised in LAZY_PLACEHOLDER_STRINGS
                # Substring match for longer phrases (avoids over-matching short words)
                if not is_lazy:
                    is_lazy = any(
                        ph in normalised for ph in LAZY_PLACEHOLDER_STRINGS if len(ph) > 8
                    )
                if is_lazy:
                    logger.warning(
                        "[PlaceholderWipe] %s / %s: '%s' is a lazy placeholder — wiped.",
                        product.product_name,
                        label,
                        fact.value,
                    )
                    fact.value = "REJECT"
                    fact.evidence_weight = 0
                    fact.confidence = 0
                    wiped_count += 1
        if wiped_count:
            logger.info(
                "[PlaceholderWipe] Wiped %d lazy placeholder value(s) across %d product(s).",
                wiped_count,
                len(products),
            )
        return products

    # ------------------------------------------------------------------
    # Phase 10.2 — BEV Range numeric enforcement
    # ------------------------------------------------------------------

    @classmethod
    async def _enforce_bev_range_numeric(
        cls, products: list[ExtractedProduct]
    ) -> list[ExtractedProduct]:
        """
        For every Battery Electric Vehicle product:
        - If the Range field is absent → skip (handled by recovery tiers).
        - If the Range field value contains NO numeric characters → the value
          is a text description (e.g. "Range varies by load") which is useless
          for procurement.  The field is re-submitted to the Tier-5 Gemini LLM
          with an explicit constraint:
            "You MUST return a numeric estimation in kilometres based on the
             battery capacity and vehicle class.  Do not return text statements."
        """
        settings = cls._get_settings()

        for product in products:
            if not cls._is_bev(product):
                continue

            range_fact = product.attributes.get("Range")
            if range_fact is None:
                continue
            if not isinstance(range_fact, FactValue) or not range_fact.value:
                continue
            if range_fact.value in ("", "REJECT"):
                continue

            # If there is already a digit in the value → OK, nothing to fix.
            if _HAS_DIGIT_RE.search(range_fact.value):
                continue

            logger.warning(
                "[BEVRangeGate] %s — Range '%s' has no numeric value. "
                "Re-prompting Tier-5 LLM with numeric constraint.",
                product.product_name,
                range_fact.value,
            )

            recovered = await cls._llm_numeric_range_recovery(product, settings)
            if recovered:
                product.attributes["Range"] = recovered
                logger.info(
                    "[BEVRangeGate] %s — Range recovered numerically: '%s'.",
                    product.product_name,
                    recovered.value,
                )
            else:
                # Wipe the useless text so the report shows it as missing
                range_fact.value = "REJECT"
                range_fact.evidence_weight = 0
                logger.warning(
                    "[BEVRangeGate] %s — numeric Range recovery failed; field wiped.",
                    product.product_name,
                )

        return products

    @classmethod
    async def _llm_numeric_range_recovery(
        cls, product: ExtractedProduct, settings
    ) -> Optional[FactValue]:
        """Call Gemini with a strict numeric-km constraint for BEV Range."""
        if not getattr(settings, "gemini_api_key", None):
            return None

        known = {
            label: fact.value
            for label, fact in product.attributes.items()
            if isinstance(fact, FactValue) and fact.value not in ("", "REJECT", None)
        }

        prompt = (
            "You are a commercial vehicle data engineer. "
            "Estimate the driving range in kilometres for the following Battery Electric Vehicle. "
            "You MUST return a numeric estimation in kilometres based on battery capacity and "
            "vehicle class. Do NOT return text statements, qualitative descriptions, or ranges "
            "like 'varies'. Return strict JSON with keys: value (string, e.g. '250 km'), "
            "confidence (integer 0-100), reason (string). "
            f"Vehicle: {product.product_name} | OEM: {product.manufacturer} "
            f"| Category: {product.category} "
            f"| Known facts: {json.dumps(known)}"
        )

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{getattr(settings, 'gemini_model', 'gemini-pro')}:generateContent"
        )

        try:
            import httpx

            async with httpx.AsyncClient(
                timeout=getattr(settings, "live_provider_timeout", 30)
            ) as client:
                response = await client.post(
                    url,
                    params={"key": settings.gemini_api_key},
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                response.raise_for_status()
                payload = response.json()

            candidates = payload.get("candidates", [])
            first = candidates[0] if candidates else {}
            content = first.get("content", {}) if isinstance(first, dict) else {}
            parts = content.get("parts", []) if isinstance(content, dict) else []
            text = "\n".join(str(p.get("text") or "") for p in parts if isinstance(p, dict)).strip()

            data = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group(0))
            value = str(data.get("value") or "").strip()
            confidence = int(data.get("confidence") or 0)

            # Validate: the returned value MUST contain at least one digit
            if not value or not _HAS_DIGIT_RE.search(value) or confidence < 50:
                logger.warning(
                    "[BEVRangeGate] LLM returned non-numeric or low-confidence range: '%s' (%d%%)",
                    value,
                    confidence,
                )
                return None

            return FactValue(
                value=value,
                source=product.source_url or "",
                evidence_weight=min(confidence, 72),
                evidence_text=str(data.get("reason") or "Numeric range estimated by Tier-5 LLM."),
                source_tier=5,
                confidence=confidence,
                recovery_method="llm_inferred",
                field_key="range",
                value_type="number",
                unit="km",
            )

        except Exception as exc:
            logger.warning("[BEVRangeGate] LLM numeric range call failed: %s", exc)
            return None

    # ------------------------------------------------------------------
    # Phase 10.2 helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _is_bev(product: ExtractedProduct) -> bool:
        """Return True if this product is a Battery Electric Vehicle."""
        profile = " ".join(
            [
                product.product_name or "",
                product.category or "",
                product.vehicle_type or "",
            ]
        ).lower()
        pt_fact = product.attributes.get("Powertrain")
        if pt_fact and isinstance(pt_fact, FactValue):
            profile += " " + (pt_fact.value or "").lower()
        return any(tok in profile for tok in _BEV_TOKENS)

    @staticmethod
    def _get_settings():
        """Lazy-import settings to avoid circular imports."""
        try:
            from app.core.config import get_settings

            return get_settings()
        except Exception:
            return type("_S", (), {"gemini_api_key": None})()

    @classmethod
    def _build_search_queries(
        cls,
        products: list[ExtractedProduct],
        fields_to_recover: list[str],
    ) -> dict[str, list[SearchQuery]]:
        """Build semantic search queries for missing fields."""
        queries_by_field = {field: [] for field in fields_to_recover}

        for product in products:
            for field in fields_to_recover:
                # Skip if field already present with high confidence
                if cls._has_field_with_confidence(product, field, threshold=75):
                    continue

                # Build search query
                # Build search query — trim verbose OEM/model names to prevent Tavily 432 errors
                oem = (product.manufacturer or "Unknown").strip()
                model = (product.product_name or "Model").strip()

                # Deduplicate: if model name already starts with OEM name, strip the prefix
                if model.lower().startswith(oem.lower()):
                    model = model[len(oem):].strip()

                # Truncate to keep queries short
                oem = oem[:40].strip()
                model = model[:40].strip()

                if field in cls.SEARCH_PATTERNS:
                    pattern = cls.SEARCH_PATTERNS[field]
                    primary_terms = [
                        t.format(oem=oem, model=model)[:150] for t in pattern["primary"]
                    ]
                    fallback_terms = [
                        t.format(oem=oem, model=model)[:150] for t in pattern["fallback"]
                    ]

                    query = SearchQuery(
                        field_name=field,
                        oem_name=oem,
                        model_name=model,
                        search_terms=primary_terms,
                        fallback_terms=fallback_terms,
                    )
                    queries_by_field[field].append(
                        (f"{product.manufacturer}::{product.product_name}", query)
                    )

        return queries_by_field

    async def _execute_batch_searches(
        self,
        queries_by_field: dict[str, list[tuple[str, SearchQuery]]],
    ) -> dict[str, list[dict]]:
        """Execute batch web searches using Tavily API."""
        results = {}

        for field, query_list in queries_by_field.items():
            if not query_list:
                continue

            logger.info(f"Searching for {field} ({len(query_list)} products)...")
            field_results = []

            # Execute searches in batches
            for product_id, query in query_list:
                try:
                    search_result = await self._tavily_search(
                        query.search_terms[0],
                        fallback_query=query.fallback_terms[0] if query.fallback_terms else None,
                    )
                    if search_result:
                        field_results.append(
                            {
                                "product_id": product_id,
                                "field": field,
                                "result": search_result,
                            }
                        )
                except asyncio.TimeoutError:
                    logger.warning(f"Search timeout for {field} on {product_id}")
                except Exception as exc:
                    logger.warning(f"Search failed for {field} on {product_id}: {exc}")

            results[field] = field_results

        return results

    async def _tavily_search(
        self,
        query: str,
        fallback_query: Optional[str] = None,
        max_results: int = 5,
    ) -> Optional[dict]:
        """Execute Tavily API search with fallback."""
        tavily_key = self._get_tavily_key()
        if not tavily_key:
            logger.warning("TAVILY_API_KEY not configured, skipping web search")
            return None

        # Cap query length — Tavily returns 432 for queries > ~400 chars
        query = query[:400].strip()

        async def _do_search(q: str) -> Optional[dict]:
            try:
                import httpx
                async with httpx.AsyncClient(timeout=self.SEARCH_TIMEOUT) as client:
                    payload = {
                        "query": q,
                        "include_answer": True,
                        "max_results": max_results,
                    }
                    headers = {"Authorization": f"Bearer {tavily_key}"}
                    response = await client.post(
                        "https://api.tavily.com/search",
                        json=payload,
                        headers=headers,
                    )
                    response.raise_for_status()
                    return response.json()
            except Exception as exc:
                logger.warning(f"Tavily search failed for '{q}': {exc}")
                return None

        # Track primary API call
        self._websearch_stats["api_calls"] += 1
        
        result = await _do_search(query)
        if result:
            # Track results
            num_results = len(result.get("results", []))
            self._websearch_stats["pages_scraped"] += num_results
            self._websearch_stats["websites_visited"] += num_results
            return result

        if fallback_query:
            # Track fallback API call
            self._websearch_stats["api_calls"] += 1
            result = await _do_search(fallback_query[:400].strip())
            if result:
                num_results = len(result.get("results", []))
                self._websearch_stats["pages_scraped"] += num_results
                self._websearch_stats["websites_visited"] += num_results
            return result

        return None

    @classmethod
    def _apply_search_results(
        cls,
        products: list[ExtractedProduct],
        search_results: dict[str, list[dict]],
    ) -> list[ExtractedProduct]:
        """Parse search results and update products with recovered values."""
        product_map = {f"{p.manufacturer}::{p.product_name}": p for p in products}

        for field, results in search_results.items():
            for result in results:
                product_id = result["product_id"]
                search_result = result["result"]

                if product_id not in product_map:
                    continue

                product = product_map[product_id]

                # Extract value from search results
                extracted_value = cls._extract_value_from_search(
                    field,
                    search_result,
                )

                if extracted_value:
                    # Create FactValue with correct schema fields
                    fact = FactValue(
                        value=extracted_value["value"],
                        source="Web Search (Tavily)",
                        source_tier=5,  # max allowed is 5
                        evidence_weight=extracted_value.get("confidence", 50),
                        confidence=extracted_value.get("confidence", 50),
                        recovery_method="web_search",
                        verification_status=VerificationStatus.VERIFIED,
                    )
                    product.attributes[field] = fact
                    logger.info(f"Recovered {field} for {product.product_name} via web search")

        return products

    @classmethod
    def _extract_value_from_search(
        cls,
        field: str,
        search_result: dict,
    ) -> Optional[dict]:
        """Extract field value from Tavily search result."""
        try:
            # Try answer field first
            if "answer" in search_result:
                text = search_result["answer"]
                value = cls._parse_field_value(field, text)
                if value:
                    return {
                        "value": value,
                        "confidence": 65,
                    }

            # Try search results
            if "results" in search_result:
                for result in search_result["results"]:
                    text = result.get("content", "") + " " + result.get("title", "")
                    value = cls._parse_field_value(field, text)
                    if value:
                        return {
                            "value": value,
                            "confidence": 60,
                        }

        except Exception as exc:
            logger.warning(f"Failed to parse search result for {field}: {exc}")

        return None

    @classmethod
    def _parse_field_value(cls, field: str, text: str) -> Optional[str]:
        """Extract field value from text using regex patterns."""
        if field not in cls.EXTRACTION_PATTERNS:
            return None

        pattern = cls.EXTRACTION_PATTERNS[field]
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1) if match.groups() else match.group(0)

        return None

    @classmethod
    def _has_field_with_confidence(
        cls,
        product: ExtractedProduct,
        field: str,
        threshold: int = 75,
    ) -> bool:
        """Check if product already has field with sufficient confidence."""
        if field not in product.attributes:
            return False

        fact = product.attributes[field]
        if isinstance(fact, FactValue):
            return fact.confidence >= threshold

        return True  # Non-FactValue (direct data) assumed high confidence
