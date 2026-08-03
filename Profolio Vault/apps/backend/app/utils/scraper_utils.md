# scraper_utils.py

**Path:** `apps\backend\app\utils\scraper_utils.py`

## Imports
- `typing`
- `asyncio`
- `app.services.live_research`
- `app.agents.reader`

## Classes
- `TieredScraperMixin`

## Functions

## Source Code
```python
from typing import List, Optional
import asyncio

from app.services.live_research import LiveResearchService


class TieredScraperMixin:
    """Provides unified access to Tavily and Firecrawl across all recovery agents."""

    async def execute_tiered_search(
        self, company_name: str, product_name: str, tier: int, keywords: List[str]
    ) -> Optional[str]:
        # Tier 5 is batched LLM fallback, skip live search here
        if tier == 5:
            return None

        # Build query string based on tier
        search_query = ""
        base_str = f"{company_name} {product_name}"
        kw_str = " ".join(keywords)

        if tier == 1:
            # Official OEM Domain focus. Let LiveResearchService handle the domain if configured.
            search_query = f"{base_str} official site {kw_str} specification brochure"
        elif tier == 2:
            search_query = f"{base_str} {kw_str} ICAT OR ARAI OR Vahan approval spec"
        elif tier == 3 or tier == 4:
            search_query = f"site:truckjunction.com OR site:truckdekho.com OR site:91trucks.com {base_str} {kw_str}"

        try:
            # Enforce 12s timeout internally inside wait_for just as an extra guard,
            # though LiveResearchService has its own timeout
            raw_docs = await asyncio.wait_for(
                self._discover_and_scrape(search_query, company_name), timeout=12.0
            )
            if not raw_docs:
                return None
            return "\n".join([doc for doc in raw_docs])
        except asyncio.TimeoutError:
            print(f"Timeout occurred during tier {tier} search for {company_name} {product_name}")
            return None
        except Exception as e:
            print(f"Error during tier {tier} search: {e}")
            return None

    async def _discover_and_scrape(self, search_query: str, manufacturer: str) -> List[str]:
        service = LiveResearchService()
        if not service.enabled:
            return []

        discovered_sources = await service.search(search_query, manufacturer)

        # We simulate fetching raw content here.
        # Actually LiveResearchService returns DiscoveredSource. We would normally pass this to WebReader/Firecrawl.
        # Assuming LiveResearchService search fetches snippets, we can combine snippets as a baseline.
        # To truly integrate Firecrawl/WebReader:
        from app.agents.reader import WebReader

        reader = WebReader()

        raw_texts = []
        for src in discovered_sources[:3]:  # limit to top 3 for speed
            try:
                raw_doc = await reader.read(src)
                if raw_doc and raw_doc.raw_text:
                    raw_texts.append(raw_doc.raw_text)
            except Exception:
                # Add snippet as fallback
                if src.seed_text:
                    raw_texts.append(src.seed_text)

        return raw_texts

```
