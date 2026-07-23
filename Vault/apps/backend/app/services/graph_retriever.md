# graph_retriever.py

**Path:** `apps\backend\app\services\graph_retriever.py`

## Imports
- `dataclasses`
- `typing`
- `app.core.config`
- `app.services.graph_repository`

## Classes
- `GraphRetrievalResult`
- `GraphRetriever`

## Functions
- `__init__`
- `_citations`

## Source Code
```python
from dataclasses import dataclass
from typing import Any

from app.core.config import get_settings
from app.services.graph_repository import GraphRepository


@dataclass(frozen=True)
class GraphRetrievalResult:
    facts: list[dict[str, Any]]
    paths: list[dict[str, Any]]
    citations: list[dict[str, Any]]


class GraphRetriever:
    def __init__(self, repository: GraphRepository | None = None) -> None:
        self.repository = repository or GraphRepository()
        self.settings = get_settings()

    async def retrieve(
        self, query: str, *, depth: int | None = None, limit: int = 20
    ) -> GraphRetrievalResult:
        facts = await self.repository.find_products(query, limit=limit)
        paths = await self.repository.neighborhood(
            query, depth or self.settings.graph_default_hop_depth, limit=limit * 4
        )
        citations = self._citations(paths)
        return GraphRetrievalResult(facts=facts, paths=paths, citations=citations)

    def _citations(self, paths: list[dict[str, Any]]) -> list[dict[str, Any]]:
        seen: set[str] = set()
        citations: list[dict[str, Any]] = []
        for path in paths:
            for node in path.get("nodes", []):
                labels = set(node.get("labels") or [])
                url = node.get("url")
                if "Source" in labels and url and url not in seen:
                    citations.append({"url": url, "title": node.get("name") or url})
                    seen.add(url)
        return citations

```
