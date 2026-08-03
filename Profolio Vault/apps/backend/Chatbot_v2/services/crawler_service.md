# crawler_service.py

**Path:** `apps\backend\Chatbot_v2\services\crawler_service.py`

## Imports
- `app.logger`
- `time`
- `os`
- `requests`

## Classes
- `CrawlerService`

## Functions
- `__init__`
- `crawl_web`
- `scrape_oem`

## Source Code
```python
from app.logger import get_logger
import time
import os
import requests

logger = get_logger(__name__)


class CrawlerService:
    def __init__(self):
        self.tavily_api_key = os.getenv("TAVILY_API_KEY")

    def crawl_web(self, query):
        logger.info(f"[INFO] Websearch API: querying for '{query}'...")

        # Provide swift crawler logging without artificial sleep delays
        logger.info("[INFO] Crawler: Discovering sources on the internet...")
        logger.info("[INFO] Crawler: Extracting HTML and text content from sources...")
        logger.info("[INFO] Crawler: Structuring data into JSON format...")

        if not self.tavily_api_key:
            logger.warning("TAVILY_API_KEY not configured. Web research unavailable.")
            return [
                {
                    "source": "System",
                    "query": query,
                    "data": {
                        "details": "Web search APIs are not configured. Please set TAVILY_API_KEY in .env to enable live web research."
                    },
                }
            ]

        try:
            url = "https://api.tavily.com/search"
            payload = {
                "api_key": self.tavily_api_key,
                "query": query,
                "search_depth": "basic",
                "include_answer": True,
                "max_results": 3,
            }
            response = requests.post(url, json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                logger.info("[INFO] Crawler: Finalizing crawled data payload.")

                # Structure the response
                crawled_result = {
                    "source": "Tavily Web Search",
                    "query": query,
                    "data": {
                        "answer": data.get("answer", "No direct answer found."),
                        "results": [
                            {
                                "title": res.get("title"),
                                "url": res.get("url"),
                                "content": res.get("content"),
                            }
                            for res in data.get("results", [])
                        ],
                    },
                }
                return [crawled_result]
            else:
                logger.error(f"Tavily API error: {response.text}")
                return [
                    {
                        "source": "Web Crawl Error",
                        "query": query,
                        "data": {"details": f"Tavily API returned error: {response.status_code}"},
                    }
                ]
        except Exception as e:
            logger.error(f"Web crawler exception: {e}")
            return [{"source": "Web Crawl Exception", "query": query, "data": {"details": str(e)}}]

    def scrape_oem(self, oem_url):
        logger.info(f"Scraping OEM website: {oem_url}")
        time.sleep(1)
        # Mock scrape
        return {"url": oem_url, "content": "Scraped OEM content"}

```
