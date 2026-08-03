# vector_service.py

**Path:** `apps\backend\app\vector\vector_service.py`

## Imports
- `hashlib`
- `math`

## Classes
- `VectorService`

## Functions
- `__init__`
- `embed`
- `_cosine`

## Source Code
```python
import hashlib
import math


class VectorService:
    def __init__(self) -> None:
        self._documents: list[tuple[str, list[float], str]] = []

    async def index(self, key: str, text: str) -> None:
        self._documents.append((key, self.embed(text), text))

    async def search(self, query: str, limit: int = 5) -> list[dict]:
        qv = self.embed(query)
        scored = [
            {"key": key, "score": self._cosine(qv, vec), "text": text}
            for key, vec, text in self._documents
        ]
        return sorted(scored, key=lambda item: item["score"], reverse=True)[:limit]

    def embed(self, text: str, dims: int = 64) -> list[float]:
        vec = [0.0] * dims
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = digest[0] % dims
            vec[idx] += 1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def _cosine(self, a: list[float], b: list[float]) -> float:
        return sum(x * y for x, y in zip(a, b, strict=False))

```
