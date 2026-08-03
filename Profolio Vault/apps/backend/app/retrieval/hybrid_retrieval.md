# hybrid_retrieval.py

**Path:** `apps\backend\app\retrieval\hybrid_retrieval.py`

## Imports
- `dataclasses`
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.knowledge_graph`
- `app.vector.vector_service`
- `re`

## Classes
- `RetrievalHit`
- `HybridRetrievalService`

## Functions
- `__init__`
- `_exact_model_hits`
- `_structured_hits`
- `_graph_hits`
- `_dedupe`

## Source Code
```python
from dataclasses import dataclass

from app.schemas.enums import VerificationStatus
from app.schemas.research import ExtractedProduct
from app.services.knowledge_graph import KnowledgeGraphService
from app.vector.vector_service import VectorService


@dataclass(frozen=True)
class RetrievalHit:
    source: str
    key: str
    text: str
    score: float


import re

MODEL_CODE_RE = re.compile(r"\b[a-z]?\d{1,4}(?:\.\d+[a-z]?|[a-z])?\b", re.IGNORECASE)

# Fields that get a score boost in structured retrieval
PRIORITY_FIELDS = {
    "Payload",
    "GVW",
    "GVW/GTW",
    "GCW",
    "GTW",
    "Price",
    "Ex-Showroom Price",
    "Primary Application",
    "Secondary Application",
    "Target Industry",
    "Powertrain",
    "Battery Capacity",
    "Range",
}

# Graph relationships that expand competitor and application context
COMPETITOR_RELATIONSHIPS = {"competes_with", "competes_against"}
APPLICATION_RELATIONSHIPS = {"used_for", "serves", "has_application"}


class HybridRetrievalService:
    """Registry-first hybrid retrieval with graph-aware ranking.

    Retrieval order and ranking (Phase-4/5):
    1. Exact product model match from registry (score=1.0)
    2. Structured facts from registry (score 0.80-0.98 by field priority)
    3. Graph-context hits (competitors, applications, industries) (score 0.82-0.88)
    4. Vector search (semantic similarity, capped at 0.72)

    Final ranking favors: exact match > structured facts > graph context > vector.
    """

    def __init__(self, vector: VectorService, graph: KnowledgeGraphService) -> None:
        self.vector = vector
        self.graph = graph

    async def retrieve(
        self,
        query: str,
        products: list[ExtractedProduct],
        limit: int = 20,
    ) -> list[RetrievalHit]:
        hits: list[RetrievalHit] = []

        # Layer 1: Exact model code / product name match
        hits.extend(self._exact_model_hits(query, products))

        # Layer 2: Structured registry facts
        hits.extend(self._structured_hits(query, products))

        # Layer 3: Graph-context (competitors, applications, industries)
        hits.extend(self._graph_hits(query, products))

        # Layer 4: Vector semantic search (unstructured evidence recall)
        for row in await self.vector.search(query, limit=limit):
            hits.append(
                RetrievalHit(
                    source="vector",
                    key=row["key"],
                    text=row["text"],
                    # Cap vector scores below structured evidence
                    score=min(float(row["score"]), 0.72),
                )
            )

        return self._dedupe(hits)[:limit]

    # ──────────────────────────────────────────────────────────────────────────
    # Layer 1 — Exact model match
    # ──────────────────────────────────────────────────────────────────────────

    def _exact_model_hits(self, query: str, products: list[ExtractedProduct]) -> list[RetrievalHit]:
        codes = {match.group(0).lower() for match in MODEL_CODE_RE.finditer(query)}
        q_lower = query.lower()
        hits: list[RetrievalHit] = []
        for product in products:
            name_lower = product.product_name.lower()
            manufacturer_lower = product.manufacturer.lower()
            if (
                name_lower in q_lower
                or manufacturer_lower in q_lower
                or any(code in name_lower for code in codes)
            ):
                hits.append(
                    RetrievalHit(
                        source="exact",
                        key=product.product_name,
                        text=f"{product.product_name} ({product.manufacturer}) — exact match",
                        score=1.0,
                    )
                )
        return hits

    # ──────────────────────────────────────────────────────────────────────────
    # Layer 2 — Structured registry facts
    # ──────────────────────────────────────────────────────────────────────────

    def _structured_hits(self, query: str, products: list[ExtractedProduct]) -> list[RetrievalHit]:
        q = query.lower()
        hits: list[RetrievalHit] = []
        for product in products:
            for label, fact in product.attributes.items():
                if fact.verification_status == VerificationStatus.REJECT:
                    continue
                if fact.value == "REJECT" or not fact.value:
                    continue
                # Only surface facts relevant to the query
                label_lower = label.lower()
                product_lower = product.product_name.lower()
                manufacturer_lower = product.manufacturer.lower()
                relevant = (
                    label_lower in q
                    or product_lower in q
                    or manufacturer_lower in q
                    or any(token in label_lower for token in q.split() if len(token) > 3)
                )
                if not relevant:
                    continue

                # Priority fields get a score bonus
                base_score = fact.evidence_weight / 100
                priority_bonus = 0.15 if label in PRIORITY_FIELDS else 0.0
                score = min(base_score + priority_bonus, 0.98)

                hits.append(
                    RetrievalHit(
                        source="structured",
                        key=f"{product.product_name}:{label}",
                        text=f"{product.product_name} {label}: {fact.value}",
                        score=score,
                    )
                )
        return hits

    # ──────────────────────────────────────────────────────────────────────────
    # Layer 3 — Knowledge graph context
    # ──────────────────────────────────────────────────────────────────────────

    def _graph_hits(self, query: str, products: list[ExtractedProduct]) -> list[RetrievalHit]:
        q = query.lower()
        query_tokens = {token for token in q.split() if len(token) > 3}
        hits: list[RetrievalHit] = []

        for text in self.graph.context(products):
            text_lower = text.lower()
            if not any(token in text_lower for token in query_tokens):
                continue

            # Competitor and application graph edges get higher scores
            score = 0.82
            for rel in COMPETITOR_RELATIONSHIPS:
                if rel in text_lower:
                    score = 0.88
                    break
            for rel in APPLICATION_RELATIONSHIPS:
                if rel in text_lower:
                    score = max(score, 0.85)
                    break

            hits.append(RetrievalHit(source="graph", key=text, text=text, score=score))
        return hits

    # ──────────────────────────────────────────────────────────────────────────
    # Deduplication and ranking
    # ──────────────────────────────────────────────────────────────────────────

    def _dedupe(self, hits: list[RetrievalHit]) -> list[RetrievalHit]:
        """Keep best score per (source, key) combination; rank descending by score."""
        best: dict[str, RetrievalHit] = {}
        for hit in hits:
            # Use source+key as dedup key (truncate text to prevent over-dedup)
            dedup_key = f"{hit.source}:{hit.key}:{hit.text[:80]}"
            if dedup_key not in best or hit.score > best[dedup_key].score:
                best[dedup_key] = hit
        return sorted(best.values(), key=lambda h: h.score, reverse=True)

```
