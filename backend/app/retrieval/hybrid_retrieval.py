import re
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


MODEL_CODE_RE = re.compile(r"\b[a-z]?\d{1,4}(?:\.\d+[a-z]?|[a-z])?\b", re.IGNORECASE)


class HybridRetrievalService:
    def __init__(self, vector: VectorService, graph: KnowledgeGraphService) -> None:
        self.vector = vector
        self.graph = graph

    async def retrieve(self, query: str, products: list[ExtractedProduct], limit: int = 8) -> list[RetrievalHit]:
        hits: list[RetrievalHit] = []
        hits.extend(self._structured_hits(query, products))
        hits.extend(self._exact_model_hits(query, products))
        hits.extend(self._graph_hits(query, products))
        for row in await self.vector.search(query, limit=limit):
            hits.append(RetrievalHit(source="vector", key=row["key"], text=row["text"], score=float(row["score"])))
        return self._dedupe(hits)[:limit]

    def _structured_hits(self, query: str, products: list[ExtractedProduct]) -> list[RetrievalHit]:
        q = query.lower()
        hits: list[RetrievalHit] = []
        for product in products:
            for label, fact in product.attributes.items():
                if fact.verification_status == VerificationStatus.REJECT:
                    continue
                if label.lower() in q or product.product_name.lower() in q or product.manufacturer.lower() in q:
                    hits.append(RetrievalHit("structured", f"{product.product_name}:{label}", f"{product.product_name} {label}: {fact.value}", fact.evidence_weight / 100))
        return hits

    def _exact_model_hits(self, query: str, products: list[ExtractedProduct]) -> list[RetrievalHit]:
        codes = {match.group(0).lower() for match in MODEL_CODE_RE.finditer(query)}
        hits: list[RetrievalHit] = []
        for product in products:
            name = product.product_name.lower()
            if any(code in name for code in codes) or name in query.lower():
                hits.append(RetrievalHit("exact", product.product_name, product.product_name, 1.0))
        return hits

    def _graph_hits(self, query: str, products: list[ExtractedProduct]) -> list[RetrievalHit]:
        q = query.lower()
        hits: list[RetrievalHit] = []
        for text in self.graph.context(products):
            if any(token in text for token in q.split() if len(token) > 3):
                hits.append(RetrievalHit("graph", text, text, 0.85))
        return hits

    def _dedupe(self, hits: list[RetrievalHit]) -> list[RetrievalHit]:
        best: dict[str, RetrievalHit] = {}
        for hit in hits:
            key = f"{hit.source}:{hit.key}:{hit.text[:80]}"
            if key not in best or hit.score > best[key].score:
                best[key] = hit
        return sorted(best.values(), key=lambda hit: hit.score, reverse=True)

