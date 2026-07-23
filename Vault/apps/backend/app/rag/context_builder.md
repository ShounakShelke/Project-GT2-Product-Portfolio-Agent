# context_builder.py

**Path:** `apps\backend\app\rag\context_builder.py`

## Imports
- `dataclasses`
- `typing`

## Classes
- `HybridContext`
- `ContextBuilder`

## Functions
- `build`
- `prompt_context`
- `_fact_text`
- `_path_text`
- `_document_text`

## Source Code
```python
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class HybridContext:
    graph_facts: list[str]
    document_facts: list[str]
    reasoning_paths: list[str]
    citations: list[dict[str, Any]]


class ContextBuilder:
    def build(
        self,
        graph_rows: list[dict[str, Any]],
        paths: list[dict[str, Any]],
        documents: list[dict[str, Any]] | None = None,
        citations: list[dict[str, Any]] | None = None,
    ) -> HybridContext:
        graph_facts = [self._fact_text(row) for row in graph_rows if row]
        reasoning_paths = [self._path_text(path) for path in paths if path]
        document_facts = [self._document_text(doc) for doc in (documents or [])]
        return HybridContext(
            graph_facts=[fact for fact in graph_facts if fact][:24],
            document_facts=[fact for fact in document_facts if fact][:24],
            reasoning_paths=[path for path in reasoning_paths if path][:12],
            citations=citations or [],
        )

    def prompt_context(self, context: HybridContext) -> str:
        sections = [
            "GRAPH FACTS",
            *context.graph_facts,
            "REASONING PATHS",
            *context.reasoning_paths,
            "DOCUMENT FACTS",
            *context.document_facts,
        ]
        if context.citations:
            sections.extend(
                [
                    "SOURCES",
                    *[f"- {item.get('title')}: {item.get('url')}" for item in context.citations],
                ]
            )
        return "\n".join(sections)

    def _fact_text(self, row: dict[str, Any]) -> str:
        node = row.get("node") or row
        labels = ",".join(row.get("labels") or node.get("labels") or [])
        name = node.get("name") or node.get("id")
        score = row.get("score")
        return (
            f"{labels}: {name} (score={score:.2f})"
            if isinstance(score, float)
            else f"{labels}: {name}"
        )

    def _path_text(self, path: dict[str, Any]) -> str:
        nodes = [node.get("name") or node.get("id") for node in path.get("nodes", [])]
        relationships = path.get("relationships", [])
        if not nodes:
            return ""
        parts = [str(nodes[0])]
        for index, relationship in enumerate(relationships):
            target = nodes[index + 1] if index + 1 < len(nodes) else "?"
            parts.append(f"-[:{relationship}]-> {target}")
        return " ".join(parts)

    def _document_text(self, doc: dict[str, Any]) -> str:
        title = doc.get("title") or doc.get("source") or "Document"
        text = doc.get("text") or doc.get("content") or ""
        return f"{title}: {text[:500]}"

```
