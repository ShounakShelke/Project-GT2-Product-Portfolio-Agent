# context_ranker.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\context_ranker.py`

## Imports
- `json`
- `typing`

## Classes
- `ContextRanker`

## Functions
- `__init__`
- `rank_contexts`
- `_calculate_score`

## Source Code
```python
import json
from typing import List, Dict, Any

class ContextRanker:
    """
    Ranks retrieved contexts based on various relevance factors.
    """
    
    def __init__(self):
        # Weights for scoring
        self.weights = {
            'exact_entity_match': 20,
            'product_match': 15,
            'oem_match': 10,
            'query_relevance': 25,
            'source_authority': 15,
            'recency': 5,
            'confidence': 10
        }
        
        self.source_authority_map = {
            'Official Website': 1.0,
            'Brochure': 0.9,
            'Neo4j': 0.8,
            'SQLite': 0.8,
            'Trusted Sources': 0.7,
            'Web Search': 0.4
        }
        
    def rank_contexts(self, query: str, entities: Dict[str, Any], contexts: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Score and rank every context.
        Return Top-K contexts only.
        """
        scored_contexts = []
        
        for ctx in contexts:
            score = self._calculate_score(query, entities, ctx)
            ctx_copy = ctx.copy()
            ctx_copy['relevance_score'] = score
            scored_contexts.append(ctx_copy)
            
        # Sort in descending order of score
        scored_contexts.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        # Return Top-K
        return scored_contexts[:top_k]
        
    def _calculate_score(self, query: str, entities: Dict[str, Any], context: Dict[str, Any]) -> float:
        score = 0.0
        content = str(context.get('content', '')).lower()
        query_lower = query.lower()
        
        # Exact entity match
        entity_match_score = 0
        products = entities.get('products', [])
        oems = entities.get('oems', [])
        
        for product in products:
            if product.lower() in content:
                entity_match_score += 1
                
        if entity_match_score > 0:
            score += self.weights['exact_entity_match']
            score += self.weights['product_match'] # Simplified product match
            
        # OEM match
        for oem in oems:
            if oem.lower() in content:
                score += self.weights['oem_match']
                break
                
        # Query relevance (simple token overlap)
        query_tokens = set(query_lower.split())
        content_tokens = set(content.split())
        overlap = len(query_tokens.intersection(content_tokens))
        if len(query_tokens) > 0:
            relevance_ratio = overlap / len(query_tokens)
            score += self.weights['query_relevance'] * relevance_ratio
            
        # Source authority
        source = context.get('source', 'Unknown')
        authority = self.source_authority_map.get(source, 0.3)
        score += self.weights['source_authority'] * authority
        
        # Recency (dummy for now)
        score += self.weights['recency'] * 0.8
        
        # Confidence
        confidence = context.get('confidence', 0.5)
        score += self.weights['confidence'] * confidence
        
        return score

```
