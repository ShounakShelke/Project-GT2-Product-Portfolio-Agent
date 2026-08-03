"""
Parallel Web Search Service.
"""
import asyncio
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ParallelSearchService:
    def __init__(self):
        # Initialize search clients (Tavily, Google, Bing)
        pass
        
    async def execute(self, query: str) -> List[Dict[str, Any]]:
        logger.info(f"Executing parallel search for: {query}")
        
        # 1. Concurrent Execution
        # If primary fails, others act as fallbacks natively by capturing all results
        results = await asyncio.gather(
            self._search_tavily(query),
            self._search_google(query),
            self._search_bing(query),
            return_exceptions=True
        )
        
        all_results = []
        for res in results:
            if isinstance(res, list):
                all_results.extend(res)
            elif isinstance(res, Exception):
                logger.warning(f"Search provider failed: {res}")
                
        # 2. Deduplication
        unique_results = self._deduplicate(all_results)
        
        # 3. Relevance Ranking
        ranked_results = self._rank(unique_results)
        
        return ranked_results

    async def _search_tavily(self, query: str) -> List[Dict[str, Any]]:
        """Primary search provider."""
        await asyncio.sleep(0.1) # Simulate network call
        return [{"source": "tavily", "content": f"Tavily result for {query}", "url": "https://tavily.com/result"}]

    async def _search_google(self, query: str) -> List[Dict[str, Any]]:
        """Fallback 1."""
        await asyncio.sleep(0.2)
        return [{"source": "google", "content": f"Google result for {query}", "url": "https://google.com/result"}]

    async def _search_bing(self, query: str) -> List[Dict[str, Any]]:
        """Fallback 2."""
        await asyncio.sleep(0.2)
        return [{"source": "bing", "content": f"Bing result for {query}", "url": "https://bing.com/result"}]

    def _deduplicate(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicates based on URL or content hash."""
        seen_urls = set()
        unique = []
        for item in results:
            url = item.get("url")
            if url not in seen_urls:
                seen_urls.add(url)
                unique.append(item)
        return unique

    def _rank(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank results based on source credibility."""
        # Prioritize Tavily > Google > Bing
        priority = {"tavily": 3, "google": 2, "bing": 1}
        return sorted(results, key=lambda x: priority.get(x.get("source", ""), 0), reverse=True)
