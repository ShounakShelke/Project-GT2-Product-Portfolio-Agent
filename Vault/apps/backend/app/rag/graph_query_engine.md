# graph_query_engine.py

**Path:** `apps\backend\app\rag\graph_query_engine.py`

## Imports
- `dataclasses`
- `typing`
- `app.rag.entity_extractor`
- `app.services.graph_retriever`

## Classes
- `GraphQueryPlan`
- `GraphQueryEngine`

## Functions
- `__init__`
- `plan`
- `_dedupe`

## Source Code
```python
from dataclasses import dataclass
from typing import Any

from app.rag.entity_extractor import ExtractedEntity
from app.services.graph_retriever import GraphRetriever, GraphRetrievalResult


@dataclass(frozen=True)
class GraphQueryPlan:
    search_terms: list[str]
    depth: int
    intent: str
    cypher_explanation: str


class GraphQueryEngine:
    def __init__(self, retriever: GraphRetriever | None = None) -> None:
        self.retriever = retriever or GraphRetriever()

    def plan(self, query: str, entities: list[ExtractedEntity]) -> GraphQueryPlan:
        terms = [entity.value for entity in entities if entity.label in {"Product", "Metric"}]
        lowered = query.lower()
        depth = (
            3
            if any(
                token in lowered
                for token in ("why", "relationship", "path", "multi-hop", "compete", "gap")
            )
            else 2
        )
        intent = (
            "comparison"
            if any(token in lowered for token in ("compare", "versus", "competitor"))
            else "portfolio_intelligence"
        )
        return GraphQueryPlan(
            search_terms=terms or [query],
            depth=depth,
            intent=intent,
            cypher_explanation="Full-text product search followed by bounded relationship traversal",
        )

    async def execute(self, plan: GraphQueryPlan, limit: int = 20) -> GraphRetrievalResult:
        merged_facts: list[dict[str, Any]] = []
        merged_paths: list[dict[str, Any]] = []
        merged_citations: list[dict[str, Any]] = []
        for term in plan.search_terms[:5]:
            result = await self.retriever.retrieve(term, depth=plan.depth, limit=limit)
            merged_facts.extend(result.facts)
            merged_paths.extend(result.paths)
            merged_citations.extend(result.citations)
        return GraphRetrievalResult(
            facts=self._dedupe(merged_facts),
            paths=self._dedupe(merged_paths),
            citations=self._dedupe(merged_citations),
        )

    def _dedupe(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        seen: set[str] = set()
        unique: list[dict[str, Any]] = []
        for row in rows:
            key = repr(sorted(row.items()))
            if key in seen:
                continue
            seen.add(key)
            unique.append(row)
        return unique

```
