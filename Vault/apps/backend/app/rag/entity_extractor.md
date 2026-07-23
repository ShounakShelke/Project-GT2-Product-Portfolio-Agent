# entity_extractor.py

**Path:** `apps\backend\app\rag\entity_extractor.py`

## Imports
- `re`
- `dataclasses`

## Classes
- `ExtractedEntity`
- `EntityExtractor`

## Functions
- `extract`
- `_dedupe`

## Source Code
```python
import re
from dataclasses import dataclass

ENTITY_PATTERNS = {
    "Product": re.compile(r"\b(?:tata\s+)?[a-z]+(?:\s+[a-z0-9.-]+){0,4}\b", re.IGNORECASE),
    "Metric": re.compile(
        r"\b(price|payload|gvw|range|passengers|fuel|technology|feature|segment|competitor)\b",
        re.IGNORECASE,
    ),
}
STOPWORDS = {
    "what",
    "which",
    "show",
    "compare",
    "with",
    "for",
    "from",
    "and",
    "the",
    "portfolio",
    "analysis",
}


@dataclass(frozen=True)
class ExtractedEntity:
    label: str
    value: str
    confidence: float


class EntityExtractor:
    def extract(self, query: str) -> list[ExtractedEntity]:
        entities: list[ExtractedEntity] = []
        for label, pattern in ENTITY_PATTERNS.items():
            for match in pattern.finditer(query):
                value = match.group(0).strip()
                if len(value) < 3 or value.lower() in STOPWORDS:
                    continue
                confidence = 0.9 if label == "Metric" else 0.68
                entities.append(ExtractedEntity(label=label, value=value, confidence=confidence))
        return self._dedupe(entities)

    def _dedupe(self, entities: list[ExtractedEntity]) -> list[ExtractedEntity]:
        best: dict[tuple[str, str], ExtractedEntity] = {}
        for entity in entities:
            key = (entity.label, entity.value.lower())
            if key not in best or entity.confidence > best[key].confidence:
                best[key] = entity
        return list(best.values())

```
