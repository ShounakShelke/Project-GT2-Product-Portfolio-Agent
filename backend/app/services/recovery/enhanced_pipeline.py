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
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
from dataclasses import dataclass
from typing import Optional

from app.schemas.research import ExtractedProduct, FactValue
from app.services.recovery.agents.base import RecoveryResult

logger = logging.getLogger(__name__)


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

    # Tavily API configuration
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
    SEARCH_TIMEOUT = 30  # seconds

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
        "Price": r'₹\s*(\d+(?:,?\d+)*(?:\.\d+)?)\s*(?:lakh|crore|lac)?',
        "Payload": r'(\d+(?:\.\d+)?)\s*(?:tonnes?|tons?|kg)',
        "Range": r'(\d+)\s*(?:km|kilometers?)',
        "Passengers": r'(\d+)\s*(?:seater|capacity|passenger)',
        "GVW": r'(\d+(?:\.\d+)?)\s*(?:tonnes?|t)',
    }

    @classmethod
    async def recover_missing_fields(
        cls,
        products: list[ExtractedProduct],
        fields_to_recover: Optional[list[str]] = None,
    ) -> list[ExtractedProduct]:
        """
        Run enhanced recovery pipeline on products.

        Args:
            products: List of products with missing fields
            fields_to_recover: Specific fields to recover (None = all)

        Returns:
            Products with recovered fields
        """
        if not products:
            return products

        if fields_to_recover is None:
            fields_to_recover = [
                "Price", "Payload", "GVW", "Passengers", "Range", "Application"
            ]

        logger.info(f"EnhancedRecoveryPipeline: recovering {len(fields_to_recover)} fields for {len(products)} products")

        # Build search queries for missing fields
        search_queries = cls._build_search_queries(products, fields_to_recover)

        if not search_queries:
            logger.info("No missing fields requiring web search recovery")
            return products

        # Execute batch web searches
        search_results = await cls._execute_batch_searches(search_queries)

        # Parse results and update products
        updated_products = cls._apply_search_results(products, search_results)

        logger.info(f"EnhancedRecoveryPipeline: recovered {len(search_results)} field(s)")
        return updated_products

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
                oem = product.manufacturer or "Unknown"
                model = product.product_name or "Model"

                if field in cls.SEARCH_PATTERNS:
                    pattern = cls.SEARCH_PATTERNS[field]
                    primary_terms = [t.format(oem=oem, model=model) for t in pattern["primary"]]
                    fallback_terms = [t.format(oem=oem, model=model) for t in pattern["fallback"]]

                    query = SearchQuery(
                        field_name=field,
                        oem_name=oem,
                        model_name=model,
                        search_terms=primary_terms,
                        fallback_terms=fallback_terms,
                    )
                    queries_by_field[field].append((f"{product.manufacturer}::{product.product_name}", query))

        return queries_by_field

    @classmethod
    async def _execute_batch_searches(
        cls,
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
                    search_result = await cls._tavily_search(
                        query.search_terms[0],
                        fallback_query=query.fallback_terms[0] if query.fallback_terms else None,
                    )
                    if search_result:
                        field_results.append({
                            "product_id": product_id,
                            "field": field,
                            "result": search_result,
                        })
                except asyncio.TimeoutError:
                    logger.warning(f"Search timeout for {field} on {product_id}")
                except Exception as exc:
                    logger.warning(f"Search failed for {field} on {product_id}: {exc}")

            results[field] = field_results

        return results

    @classmethod
    async def _tavily_search(
        cls,
        query: str,
        fallback_query: Optional[str] = None,
        max_results: int = 5,
    ) -> Optional[dict]:
        """Execute Tavily API search with fallback."""
        if not cls.TAVILY_API_KEY:
            logger.warning("TAVILY_API_KEY not configured, skipping web search")
            return None

        try:
            import httpx

            async with httpx.AsyncClient(timeout=cls.SEARCH_TIMEOUT) as client:
                payload = {
                    "api_key": cls.TAVILY_API_KEY,
                    "query": query,
                    "include_answer": True,
                    "max_results": max_results,
                }

                response = await client.post(
                    "https://api.tavily.com/search",
                    json=payload,
                )
                response.raise_for_status()
                return response.json()

        except Exception as exc:
            logger.warning(f"Tavily search failed for '{query}': {exc}")

            # Try fallback query if available
            if fallback_query:
                try:
                    import httpx
                    async with httpx.AsyncClient(timeout=cls.SEARCH_TIMEOUT) as client:
                        payload = {
                            "api_key": cls.TAVILY_API_KEY,
                            "query": fallback_query,
                            "include_answer": True,
                            "max_results": max_results,
                        }
                        response = await client.post(
                            "https://api.tavily.com/search",
                            json=payload,
                        )
                        response.raise_for_status()
                        return response.json()
                except Exception:
                    pass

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
                    # Create FactValue with source tier 5.5 (web search)
                    fact = FactValue(
                        value=extracted_value["value"],
                        source="Web Search (Tavily)",
                        source_tier=6,  # Tier 5.5 mapped to 6 for compatibility
                        confidence=extracted_value["confidence"],
                        extraction_method="web_search",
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
