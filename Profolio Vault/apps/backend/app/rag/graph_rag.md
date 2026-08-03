# graph_rag.py

**Path:** `apps\backend\app\rag\graph_rag.py`

## Imports
- `dataclasses`
- `typing`
- `app.rag.context_builder`
- `app.rag.entity_extractor`
- `app.rag.graph_query_engine`

## Classes
- `GraphRAGResult`
- `GraphRAG`

## Functions
- `__init__`
- `_strategy_answer`

## Source Code
```python
from dataclasses import dataclass
from typing import Any

from app.rag.context_builder import ContextBuilder, HybridContext
from app.rag.entity_extractor import EntityExtractor, ExtractedEntity
from app.rag.graph_query_engine import GraphQueryEngine, GraphQueryPlan


@dataclass(frozen=True)
class GraphRAGResult:
    query: str
    entities: list[ExtractedEntity]
    plan: GraphQueryPlan
    context: HybridContext
    answer: str


class GraphRAG:
    def __init__(
        self,
        extractor: EntityExtractor | None = None,
        engine: GraphQueryEngine | None = None,
        builder: ContextBuilder | None = None,
    ) -> None:
        self.extractor = extractor or EntityExtractor()
        self.engine = engine or GraphQueryEngine()
        self.builder = builder or ContextBuilder()

    async def answer(
        self, query: str, documents: list[dict[str, Any]] | None = None
    ) -> GraphRAGResult:
        entities = self.extractor.extract(query)
        plan = self.engine.plan(query, entities)
        graph_result = await self.engine.execute(plan)
        context = self.builder.build(
            graph_result.facts, graph_result.paths, documents, graph_result.citations
        )
        answer = self._strategy_answer(query, context)
        return GraphRAGResult(
            query=query, entities=entities, plan=plan, context=context, answer=answer
        )

    def _strategy_answer(self, query: str, context: HybridContext) -> str:
        if not context.graph_facts and not context.document_facts:
            return "I could not find graph-backed evidence for this query. Sync the knowledge graph or add source documents before making a recommendation."
        citations = "; ".join(
            item.get("url", "") for item in context.citations[:4] if item.get("url")
        )
        path_hint = (
            context.reasoning_paths[0] if context.reasoning_paths else "No multi-hop path found."
        )
        fact_hint = "; ".join(context.graph_facts[:5])
        return (
            f"Graph-backed answer for: {query}\n"
            f"Key evidence: {fact_hint}\n"
            f"Reasoning path: {path_hint}\n"
            f"Action: use these graph facts with the portfolio analytics engine to produce a strategy recommendation.\n"
            f"Sources: {citations or 'No source nodes returned.'}"
        )

```
