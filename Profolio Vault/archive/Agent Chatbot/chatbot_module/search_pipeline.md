# search_pipeline.py

**Path:** `archive\Agent Chatbot\chatbot_module\search_pipeline.py`

## Imports
- `time`
- `threading`
- `urllib.parse`
- `concurrent.futures`
- `tavily`
- `config`
- `duckduckgo_search`

## Classes

## Functions
- `_reset_seen_urls`
- `_is_url_new`
- `_tavily_search`
- `_ddg_search`
- `_run_ddg_enrichment`
- `_merge_and_deduplicate`
- `_rank_results`
- `search_product_catalog`
- `search_upcoming_models`
- `search_segment_comparison`

## Source Code
```python

"""
Product Portfolio Agent — Search Pipeline
====================================================
Combines Tavily and DuckDuckGo web search into a unified source pipeline
for product catalog details, upcoming models, and segment-wise comparison.

Three search tracks:
  Track A: Product Catalog  → detailed product info (name, price, payload, GVW, etc.)
  Track B: Upcoming Models  → new model launches with tentative dates (max 2 credits)
  Track C: Segment Comparison → strengths/weaknesses vs TMCV per segment

Credit Budget (per company): ~6 Tavily credits
  Track A (Catalog):    1 advanced (2 cr)
  Track B (New Models): 1 advanced (2 cr)   ← max 2 credits as specified
  Track C (Comparison): 1 advanced (2 cr)
  DDG: unlimited free enrichment
  Total: ~6 Tavily credits

Functions:
    search_product_catalog     → Track A: product catalog search
    search_upcoming_models     → Track B: upcoming new models search
    search_segment_comparison  → Track C: segment comparison vs TMCV search
"""

import time
import threading
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError

try:
    from duckduckgo_search import DDGS
    DDG_AVAILABLE = True
except ImportError:
    DDG_AVAILABLE = False

from tavily import TavilyClient

from config import (
    TAVILY_API_KEYS,
    TAVILY_EXCLUDE_DOMAINS,
    TAVILY_MAX_RESULTS,
    PRODUCT_DOMAINS,
    logger,
    source_quality_score,
    tavily_limiter,
)


# ──────────────────────────────────────────────
# DDG Timeout Configuration
# ──────────────────────────────────────────────
DDG_REQUEST_TIMEOUT = 10       # seconds per DDG HTTP request
DDG_FUTURE_TIMEOUT = 15        # seconds to wait for each DDG future result
DDG_TOTAL_TIMEOUT = 30         # hard cap on entire DDG enrichment phase (wall-clock)
DDG_MAX_WORKERS = 3            # reduced from 5 to avoid DDG rate-limiting


# ──────────────────────────────────────────────
# Credit cost by search depth
# ──────────────────────────────────────────────
_CREDITS_BY_DEPTH = {
    "basic": 1,
    "advanced": 2,
}


# ──────────────────────────────────────────────
# Global URL Deduplication
# ──────────────────────────────────────────────
_global_seen_urls = set()
_global_url_lock = threading.Lock()


def _reset_seen_urls():
    """Reset global URL dedup set (call before each search session)."""
    with _global_url_lock:
        _global_seen_urls.clear()


def _is_url_new(url: str) -> bool:
    """Thread-safe check + register for global URL dedup."""
    url_clean = url.rstrip("/")
    with _global_url_lock:
        if url_clean in _global_seen_urls:
            return False
        _global_seen_urls.add(url_clean)
        return True


# ──────────────────────────────────────────────
# Search Engine Helpers
# ──────────────────────────────────────────────

def _tavily_search(
    query: str,
    max_results: int = TAVILY_MAX_RESULTS,
    search_depth: str = "advanced",
    include_domains: list[str] | None = None,
) -> tuple[list[dict], int, str]:
    """
    Execute a Tavily search with automatic key rotation on failure.

    Returns:
        (results_list, credits_used, key_owner)
    """
    last_error = None
    credits = _CREDITS_BY_DEPTH.get(search_depth, 1)

    for owner, key in TAVILY_API_KEYS:
        try:
            tavily_limiter.wait()
            logger.info("  Tavily %s [%s]: '%s'", search_depth, owner, query[:80])
            client = TavilyClient(api_key=key)

            kwargs = {
                "query": query,
                "search_depth": search_depth,
                "max_results": max_results,
                "include_raw_content": False,
                "include_answer": False,
                "exclude_domains": TAVILY_EXCLUDE_DOMAINS,
            }
            if include_domains:
                kwargs["include_domains"] = include_domains

            response = client.search(**kwargs)
            results = [
                {
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "content": r.get("content", ""),
                    "source": "Tavily",
                }
                for r in response.get("results", [])
            ]
            logger.info("  Tavily returned %d results via key [%s] (%d credits)", len(results), owner, credits)
            return results, credits, owner

        except Exception as exc:
            last_error = exc
            logger.warning("  Tavily key [%s] failed: %s — trying next", owner, exc)
            continue

    raise RuntimeError(
        f"All {len(TAVILY_API_KEYS)} Tavily API keys failed. Last error: {last_error}"
    )


def _ddg_search(query: str, max_results: int = 5) -> list[dict]:
    """DuckDuckGo text search (past year) with timeout. Returns list of result dicts."""
    if not DDG_AVAILABLE:
        return []
    try:
        with DDGS(timeout=DDG_REQUEST_TIMEOUT) as ddgs:
            results = list(ddgs.text(query, max_results=max_results, timelimit="y"))
        return [
            {
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "content": r.get("body", ""),
                "source": "DDG",
            }
            for r in results
        ]
    except Exception as exc:
        logger.warning("  DDG search error (timeout=%ds): %s", DDG_REQUEST_TIMEOUT, exc)
        return []


def _run_ddg_enrichment(ddg_queries: list[str]) -> list[dict]:
    """
    Run DDG enrichment queries with a hard wall-clock timeout.

    Enforces DDG_TOTAL_TIMEOUT as an absolute cap regardless of the
    number of queries.  Individual futures are also capped at
    DDG_FUTURE_TIMEOUT.
    """
    if not ddg_queries:
        return []

    all_ddg_results = []
    deadline = time.monotonic() + DDG_TOTAL_TIMEOUT

    with ThreadPoolExecutor(max_workers=DDG_MAX_WORKERS) as pool:
        futures = {pool.submit(_ddg_search, q, 5): q for q in ddg_queries}

        # as_completed timeout = whichever is smaller:
        # the hard cap or the old per-future × query-count budget
        pool_timeout = min(DDG_TOTAL_TIMEOUT, DDG_FUTURE_TIMEOUT * len(ddg_queries))

        try:
            for future in as_completed(futures, timeout=pool_timeout):
                # Check wall-clock deadline before collecting each result
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    logger.warning(
                        "  DDG enrichment hit %ds total timeout — returning %d results collected so far",
                        DDG_TOTAL_TIMEOUT, len(all_ddg_results),
                    )
                    break

                try:
                    per_future_timeout = min(DDG_FUTURE_TIMEOUT, max(remaining, 0.5))
                    ddg_results = future.result(timeout=per_future_timeout)
                    all_ddg_results.extend(ddg_results)
                except TimeoutError:
                    query = futures[future]
                    logger.warning("  DDG future timed out after %ds: '%s'", DDG_FUTURE_TIMEOUT, query[:60])
                except Exception:
                    pass
        except TimeoutError:
            logger.warning(
                "  DDG as_completed timed out after %ds — returning %d results collected so far",
                pool_timeout, len(all_ddg_results),
            )

    logger.info("  DDG enrichment: %d results in %.1fs", len(all_ddg_results), DDG_TOTAL_TIMEOUT - (deadline - time.monotonic()))
    return all_ddg_results


# ──────────────────────────────────────────────
# Result Processing Helpers
# ──────────────────────────────────────────────

def _merge_and_deduplicate(results_list: list[dict]) -> list[dict]:
    """Merge and deduplicate results, preferring Tavily sources."""
    seen_urls = set()
    merged = []
    sorted_results = sorted(
        results_list, key=lambda r: 0 if r.get("source") == "Tavily" else 1
    )
    for r in sorted_results:
        url = r.get("url", "").rstrip("/")
        if url and url not in seen_urls:
            seen_urls.add(url)
            merged.append(r)
    return merged


def _rank_results(results: list[dict]) -> list[dict]:
    """Rank results by source quality score."""
    return sorted(results, key=source_quality_score)


# ──────────────────────────────────────────────
# Track A: Product Catalog Search
# ──────────────────────────────────────────────

def search_product_catalog(
    company_name: str,
    company_id: str,
) -> tuple[list[dict], int, str]:
    """
    Search for detailed product catalog information.

    Queries for product names, applications, price, payload, GVW,
    number of passengers, range — segment wise.

    Returns:
        (search_results, total_credits, key_owner)
    """
    _reset_seen_urls()
    all_results = []
    total_credits = 0
    key_owner = ""

    # Tavily advanced query (2 credits)
    tavily_query = (
        f"{company_name} commercial vehicle product range full catalog "
        f"price payload GVW specifications segment wise India 2025"
    )
    try:
        results, credits, owner = _tavily_search(
            tavily_query, search_depth="advanced",
            include_domains=PRODUCT_DOMAINS,
        )
        all_results.extend(results)
        total_credits += credits
        key_owner = owner
    except Exception as exc:
        logger.warning("  Catalog Tavily search failed: %s", exc)

    # DDG enrichment queries (free, timeout-protected)
    ddg_queries = [
        f"{company_name} commercial vehicle product lineup models price list India 2025",
        f"{company_name} truck bus van SCV LCV HCV product range specifications",
        f"{company_name} vehicle payload capacity GVW range electric diesel CNG",
        f"site:91trucks.com {company_name} specifications price",
        f"site:trucksbuses.com {company_name} models specifications",
    ]

    all_results.extend(_run_ddg_enrichment(ddg_queries))

    merged = _merge_and_deduplicate(all_results)
    ranked = _rank_results(merged)

    logger.info(
        "  Catalog search: %d results (%d credits, key=%s)",
        len(ranked), total_credits, key_owner,
    )
    return ranked, total_credits, key_owner


# ──────────────────────────────────────────────
# Track B: Upcoming New Models Search
# ──────────────────────────────────────────────

def search_upcoming_models(
    company_name: str,
    company_id: str,
) -> tuple[list[dict], int, str]:
    """
    Search for upcoming new model launches with tentative dates.

    Budget: max 2 Tavily credits (1 advanced search).

    Returns:
        (search_results, total_credits, key_owner)
    """
    _reset_seen_urls()
    all_results = []
    total_credits = 0
    key_owner = ""

    # Tavily advanced query (2 credits — max budget)
    tavily_query = (
        f"{company_name} new model launch upcoming 2025 2026 "
        f"commercial vehicle truck bus EV electric India"
    )
    try:
        results, credits, owner = _tavily_search(
            tavily_query, search_depth="advanced",
        )
        all_results.extend(results)
        total_credits += credits
        key_owner = owner
    except Exception as exc:
        logger.warning("  Upcoming models Tavily search failed: %s", exc)

    # DDG enrichment (free, timeout-protected)
    ddg_queries = [
        f"{company_name} new model launch 2025 2026 commercial vehicle",
        f"{company_name} upcoming truck bus van electric launch date India",
        f"{company_name} Auto Expo 2025 2026 new product reveal",
        f"site:autocarpro.in {company_name} new model launch 2025",
        f"site:autocarindia.com {company_name} upcoming launch 2025 2026",
    ]

    all_results.extend(_run_ddg_enrichment(ddg_queries))

    merged = _merge_and_deduplicate(all_results)
    ranked = _rank_results(merged)

    logger.info(
        "  Upcoming models search: %d results (%d credits, key=%s)",
        len(ranked), total_credits, key_owner,
    )
    return ranked, total_credits, key_owner


# ──────────────────────────────────────────────
# Track C: Segment Comparison vs TMCV Search
# ──────────────────────────────────────────────

def search_segment_comparison(
    company_name: str,
    company_id: str,
) -> tuple[list[dict], int, str]:
    """
    Search for segment-wise comparison with Tata Motors Commercial Vehicles.

    Covers: LCV, IMCV/MCV, HCV, Vans & Buses — strengths and weaknesses.
    Queries span diverse dimensions: product range, market expansion,
    government orders, technology, after-sales, and specifications.

    Returns:
        (search_results, total_credits, key_owner)
    """
    _reset_seen_urls()
    all_results = []
    total_credits = 0
    key_owner = ""

    # Tavily advanced query (2 credits)
    tavily_query = (
        f"{company_name} vs Tata Motors commercial vehicle comparison "
        f"product range market expansion government orders "
        f"strengths weaknesses LCV HCV bus India 2025"
    )
    try:
        results, credits, owner = _tavily_search(
            tavily_query, search_depth="advanced",
        )
        all_results.extend(results)
        total_credits += credits
        key_owner = owner
    except Exception as exc:
        logger.warning("  Segment comparison Tavily search failed: %s", exc)

    # DDG enrichment (free, timeout-protected)
    # Diverse queries covering product range, market expansion, govt orders,
    # technology, after-sales, and head-to-head specs
    ddg_queries = [
        f"{company_name} vs Tata Motors truck comparison product range India 2025",
        f"{company_name} vs Tata Motors LCV price payload specifications comparison",
        f"{company_name} vs Tata Motors HCV tipper haulage comparison",
        f"{company_name} vs Tata Motors bus electric comparison India",
        f"{company_name} government order state transport tender fleet contract 2024 2025",
        f"{company_name} market expansion dealer network new region India 2025",
        f"{company_name} vs Tata Motors EV electric truck bus technology innovation",
        f"{company_name} after-sales service network centres India commercial vehicle",
        # TMCV-specific queries for head-to-head context
        f"Tata Motors commercial vehicle product range Ace Prima Signa Starbus 2025",
        f"Tata Motors government order state transport electric bus tender 2024 2025",
        f"site:91trucks.com {company_name} vs Tata comparison",
        f"site:trucksbuses.com {company_name} vs Tata Motors specifications",
    ]

    all_results.extend(_run_ddg_enrichment(ddg_queries))

    merged = _merge_and_deduplicate(all_results)
    ranked = _rank_results(merged)

    logger.info(
        "  Segment comparison search: %d results (%d credits, key=%s)",
        len(ranked), total_credits, key_owner,
    )
    return ranked, total_credits, key_owner

```
