# sync_service.py

**Path:** `apps\backend\app\services\sync_service.py`

## Imports
- `typing`
- `logging`
- `app.extractors.source_loader`
- `app.extractors.crawler`

## Classes
- `SyncService`

## Functions
- `__init__`
- `_gather_urls`
- `_fuse_and_normalize_data`
- `_normalize_metrics`

## Source Code
```python
from typing import List, Dict, Any
import logging

from app.extractors.source_loader import CompanySourceLoader, CompanySource
from app.extractors.crawler import CrawlerService

logger = logging.getLogger(__name__)


class SyncService:
    def __init__(self, source_file: str = "data/sources/company_product_details.json"):
        self.source_loader = CompanySourceLoader(source_file)
        self.crawler = CrawlerService()

    async def sync_company(self, company_name: str) -> Dict[str, Any]:
        """Synchronizes data for a specific company using the source registry."""
        source = self.source_loader.get_source(company_name)
        if not source:
            logger.warning(f"No source registry found for {company_name}")
            return {"status": "error", "message": "Source registry not found"}

        logger.info(f"Starting sync for {company_name}")

        # 1. Gather all URLs for this company based on priority
        urls_to_crawl = self._gather_urls(source)

        if not urls_to_crawl:
            logger.info(f"No URLs to crawl for {company_name}")
            return {"status": "success", "crawled_count": 0}

        # 2. Crawl the URLs
        crawled_data = await self.crawler.crawl(urls_to_crawl)

        # 3. Fuse data (Placeholder for actual LLM-based or regex-based extraction and fusion)
        # In a real scenario, we'd pass `crawled_data` through an extractor that looks at the URL
        # and assigns confidence based on the source list it came from (official vs dealer vs portal).
        fused_data = self._fuse_and_normalize_data(crawled_data, source)

        # 4. Save to DB (Placeholder)
        # db.save(fused_data)

        return {
            "status": "success",
            "crawled_count": len(crawled_data),
            "urls_crawled": urls_to_crawl,
            "fused_records": len(fused_data),
        }

    def _gather_urls(self, source: CompanySource) -> List[str]:
        urls = []
        # Priority order: Official -> Brochures -> Dealer -> Trusted Sources
        for group in [
            source.official,
            source.product_pages,
            source.brochures,
            source.dealer_pages,
            source.trusted_sources,
        ]:
            for url in group:
                if url not in urls:
                    urls.append(url)

        for vehicle in source.vehicles:
            for url in vehicle.urls:
                if url not in urls:
                    urls.append(url)

        return urls

    def _fuse_and_normalize_data(
        self, crawled_data: List[Dict[str, Any]], source: CompanySource
    ) -> List[Dict[str, Any]]:
        """
        Fuses data based on source confidence:
        Official product page > Brochure > Official dealer > Press release > Trusted portal
        """
        # This is a stub where extraction logic would combine information.
        # It would normalize GVW (e.g. converting tons to kg), payload, battery capacity, etc.
        logger.info(f"Normalizing {len(crawled_data)} crawled items for {source.company}...")

        # Example normalization loop
        normalized_results = []
        # for item in crawled_data:
        #     normalized = self._normalize_metrics(item)
        #     normalized_results.append(normalized)

        return normalized_results

    def _normalize_metrics(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalizes units, GVW, payload, range, dimensions, etc."""
        # Stub
        return data

    async def sync_all(self):
        """Runs the sync pipeline for all loaded companies."""
        sources = self.source_loader.get_all_sources()
        results = {}
        for source in sources:
            res = await self.sync_company(source.company)
            results[source.company] = res
        return results

```
