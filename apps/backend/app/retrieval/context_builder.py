import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class ContextBuilder:
    """
    Context Builder
    Responsibilities:
    - Take retrieved results
    - Compress context (remove redundancies)
    - Remove duplicates
    - Rank relevance
    - Format strictly for LLM to avoid sending 5000+ tokens
    """
    
    def __init__(self):
        pass

    def build_context(self, retrieved_data: Dict[str, Any], query_intent: str) -> str:
        """
        Transforms raw retrieval hits into a concise, token-efficient prompt context.
        """
        logger.info(f"Building context from source: {retrieved_data.get('source')} for intent: {query_intent}")
        
        raw_results = retrieved_data.get("data", [])
        if not raw_results:
            return "No relevant context found."

        # 1. Source Ranking logic (Neo4j -> JSON -> SQLite)
        ranked_sources = self._rank_relevance(raw_results, query_intent)

        # 2. Remove duplicates
        unique_results = self._deduplicate(ranked_sources)

        # 3. Compress
        compressed_text = self._compress(unique_results)
        
        return compressed_text

    def _deduplicate(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        seen = set()
        deduped = []
        for res in results:
            rid = res.get('id', str(res))
            if rid not in seen:
                seen.add(rid)
                deduped.append(res)
        return deduped

    def _rank_relevance(self, results: List[Dict[str, Any]], intent: str) -> List[Dict[str, Any]]:
        # Ranks based on Source Priority: Neo4j (100) -> JSON (80) -> SQLite (60)
        # Also weights by Confidence
        def _get_score(fact):
            source_score = {"neo4j": 100, "json": 80, "sqlite": 60}.get(fact.get("source", "sqlite").lower(), 0)
            confidence = fact.get("confidence", 0)
            return source_score + confidence

        return sorted(results, key=_get_score, reverse=True)

    def _compress(self, results: List[Dict[str, Any]]) -> str:
        # Convert to highly dense text format
        lines = []
        for r in results:
            lines.append(str(r)) 
        return "\n".join(lines)
