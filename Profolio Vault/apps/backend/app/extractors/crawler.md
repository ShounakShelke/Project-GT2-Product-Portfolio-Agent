# crawler.py

**Path:** `apps\backend\app\extractors\crawler.py`

## Imports
- `hashlib`
- `typing`
- `crawlee.beautifulsoup_crawler`
- `logging`

## Classes
- `CrawlerService`

## Functions
- `__init__`

## Source Code
```python
import hashlib
from typing import List, Dict, Any
from crawlee.beautifulsoup_crawler import BeautifulSoupCrawler, BeautifulSoupCrawlingContext

import logging

logger = logging.getLogger(__name__)


class CrawlerService:
    def __init__(self, max_requests_per_crawl: int = 50, max_depth: int = 3):
        self.max_requests_per_crawl = max_requests_per_crawl
        self.max_depth = max_depth
        self.extracted_data: List[Dict[str, Any]] = []

        # Initialize the crawler
        self.crawler = BeautifulSoupCrawler(
            max_requests_per_crawl=self.max_requests_per_crawl,
        )

        @self.crawler.router.default_handler
        async def default_handler(context: BeautifulSoupCrawlingContext) -> None:
            url = context.request.url
            logger.info(f"Crawling URL: {url}")

            # Simple PDF detection
            if url.lower().endswith(".pdf"):
                logger.info(
                    f"PDF detected: {url}. In a full implementation, we'd extract text/tables here using pdfplumber."
                )
                # We would download and process the PDF here.
                # For now, we just record the URL.
                self.extracted_data.append(
                    {"url": url, "type": "pdf", "content": "PDF parsing pending..."}
                )
                return

            soup = context.soup
            if not soup:
                return

            # Extract basic info
            title = soup.title.string if soup.title else ""

            # Very basic extraction logic - would be expanded with specific selectors
            # based on the OEM's site structure or using LLMs to parse the text.
            text_content = soup.get_text(separator=" ", strip=True)

            # Hash content to avoid duplicate processing later
            content_hash = hashlib.md5(text_content.encode("utf-8")).hexdigest()

            data = {
                "url": url,
                "type": "html",
                "title": title,
                "content_hash": content_hash,
                # Store a snippet for now to avoid massive memory usage
                "content_snippet": text_content[:1000] if text_content else "",
            }

            self.extracted_data.append(data)

            # Enqueue links on the same domain up to max_depth
            # Note: Crawlee handles deduplication automatically in its RequestQueue
            await context.enqueue_links()

    async def crawl(self, start_urls: List[str]) -> List[Dict[str, Any]]:
        """Starts the crawl process with the given URLs."""
        self.extracted_data = []  # Reset for each run
        if not start_urls:
            return []

        logger.info(f"Starting crawl with {len(start_urls)} URLs.")
        await self.crawler.run(start_urls)
        return self.extracted_data

```
