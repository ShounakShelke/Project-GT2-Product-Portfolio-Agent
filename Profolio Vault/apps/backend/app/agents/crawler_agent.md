# crawler_agent.py

**Path:** `apps\backend\app\agents\crawler_agent.py`

## Imports
- `asyncio`
- `crawlee.crawlers`
- `typing`

## Classes
- `CrawlerAgent`

## Functions
- `__init__`

## Source Code
```python
import asyncio
from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext
from typing import List, Dict, Any


class CrawlerAgent:
    def __init__(self, max_requests_per_crawl: int = 50):
        self.max_requests_per_crawl = max_requests_per_crawl

    async def crawl_domain(self, start_url: str) -> List[Dict[str, Any]]:
        """
        Crawls a domain starting from start_url and extracts relevant information.
        """
        results = []

        crawler = PlaywrightCrawler(
            max_requests_per_crawl=self.max_requests_per_crawl,
        )

        @crawler.router.default_handler
        async def default_handler(context: PlaywrightCrawlingContext) -> None:
            context.log.info(f"Processing {context.request.url} ...")

            # Enqueue links on the same domain
            await context.enqueue_links()

            # Extract basic info
            title = await context.page.title()

            # Try to get readable text instead of full HTML to save space
            text_content = await context.page.evaluate("document.body.innerText")

            results.append(
                {
                    "url": context.request.url,
                    "title": title,
                    "text_content": text_content[:5000],  # Truncate for safety
                    "status_code": context.response.status if context.response else 200,
                }
            )

        await crawler.run([start_url])
        return results


if __name__ == "__main__":
    # Simple test run
    agent = CrawlerAgent(max_requests_per_crawl=2)
    asyncio.run(agent.crawl_domain("https://example.com"))

```
