# research_agent.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\agents\research_agent.py`

## Imports
- `app.logger`

## Classes
- `ResearchAgent`

## Functions
- `__init__`
- `research`

## Source Code
```python
from app.logger import get_logger

logger = get_logger(__name__)

class ResearchAgent:
    def __init__(self, crawler_service, scraper_service):
        self.crawler_service = crawler_service
        self.scraper_service = scraper_service

    def research(self, plan):
        logger.info("Executing research strategy")
        query = plan.get("query")
        web_results = self.crawler_service.crawl_web(query)
        return {"web": web_results}

```
