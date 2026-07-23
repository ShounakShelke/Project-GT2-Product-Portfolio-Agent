# graph_repository.py

**Path:** `apps\backend\app\services\graph_repository.py`

## Imports
- `typing`
- `app.services.graph_service`

## Classes
- `GraphRepository`

## Functions
- `__init__`

## Source Code
```python
from typing import Any

from app.services.graph_service import GraphService


class GraphRepository:
    def __init__(self, graph: GraphService | None = None) -> None:
        self.graph = graph or GraphService()

    async def bootstrap_schema(self, statements: list[str]) -> None:
        for statement in statements:
            if statement.strip():
                await self.graph.execute_write(statement)

    async def upsert_portfolio(self, payload: dict[str, Any]) -> None:
        await self.graph.execute_write(PORTFOLIO_UPSERT, payload)

    async def find_products(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        return await self.graph.execute_read(PRODUCT_SEARCH, {"query": query, "limit": limit})

    async def neighborhood(
        self, entity: str, depth: int = 2, limit: int = 80
    ) -> list[dict[str, Any]]:
        depth = max(1, min(depth, 4))
        cypher = NEIGHBORHOOD_TEMPLATE.format(depth=depth)
        return await self.graph.execute_read(cypher, {"entity": entity, "limit": limit})

    async def portfolio_metrics(self, oem: str) -> list[dict[str, Any]]:
        return await self.graph.execute_read(PORTFOLIO_METRICS, {"oem": oem})


PORTFOLIO_UPSERT = """
MERGE (oem:OEM {id: $oem.id})
SET oem += $oem, oem.updated_at = datetime()
MERGE (brand:Brand {id: $brand.id})
SET brand += $brand, brand.updated_at = datetime()
MERGE (oem)-[:OEM_OWNS_BRAND]->(brand)
WITH oem, brand
UNWIND $products AS item
MERGE (product:Product {id: item.product.id})
SET product += item.product, product.updated_at = datetime()
MERGE (brand)-[:BRAND_HAS_PRODUCT]->(product)
FOREACH (_ IN CASE WHEN item.category IS NULL THEN [] ELSE [1] END |
  MERGE (category:VehicleCategory {id: item.category.id})
  SET category += item.category
  MERGE (product)-[:PRODUCT_BELONGS_TO_CATEGORY]->(category)
)
FOREACH (fuel IN item.fuel_types |
  MERGE (fuelNode:FuelType {id: fuel.id})
  SET fuelNode += fuel
  MERGE (product)-[:PRODUCT_USES_TECHNOLOGY {kind: 'fuel_type'}]->(fuelNode)
)
FOREACH (variant IN item.variants |
  MERGE (variantNode:ProductVariant {id: variant.id})
  SET variantNode += variant, variantNode.updated_at = datetime()
  MERGE (product)-[:PRODUCT_HAS_VARIANT]->(variantNode)
)
FOREACH (feature IN item.features |
  MERGE (featureNode:Feature {id: feature.id})
  SET featureNode += feature
  MERGE (product)-[:PRODUCT_HAS_FEATURE]->(featureNode)
)
FOREACH (technology IN item.technologies |
  MERGE (technologyNode:Technology {id: technology.id})
  SET technologyNode += technology
  MERGE (product)-[:PRODUCT_USES_TECHNOLOGY]->(technologyNode)
)
FOREACH (segment IN item.segments |
  MERGE (segmentNode:MarketSegment {id: segment.id})
  SET segmentNode += segment
  MERGE (product)-[:PRODUCT_TARGETS_SEGMENT]->(segmentNode)
)
FOREACH (region IN item.regions |
  MERGE (regionNode:Region {id: region.id})
  SET regionNode += region
  MERGE (product)-[:PRODUCT_AVAILABLE_IN]->(regionNode)
)
FOREACH (competitor IN item.competitors |
  MERGE (competitorNode:Competitor {id: competitor.id})
  SET competitorNode += competitor
  MERGE (product)-[:PRODUCT_COMPETES_WITH]->(competitorNode)
)
FOREACH (brochure IN item.brochures |
  MERGE (brochureNode:Brochure {id: brochure.id})
  SET brochureNode += brochure
  MERGE (product)-[:PRODUCT_HAS_BROCHURE]->(brochureNode)
)
FOREACH (source IN item.sources |
  MERGE (sourceNode:Source {id: source.id})
  SET sourceNode += source
  MERGE (sourceNode)-[:SOURCE_VERIFIES_PRODUCT]->(product)
)
"""

PRODUCT_SEARCH = """
CALL db.index.fulltext.queryNodes('product_search', $query) YIELD node, score
RETURN labels(node) AS labels, node {.*} AS node, score
ORDER BY score DESC
LIMIT $limit
"""

NEIGHBORHOOD_TEMPLATE = """
MATCH (start)
WHERE toLower(start.name) CONTAINS toLower($entity) OR toLower(start.id) CONTAINS toLower($entity)
MATCH path = (start)-[*1..{depth}]-(neighbor)
RETURN [node IN nodes(path) | node {.id, .name, labels: labels(node)}] AS nodes,
       [rel IN relationships(path) | type(rel)] AS relationships,
       length(path) AS hops
ORDER BY hops ASC
LIMIT $limit
"""

PORTFOLIO_METRICS = """
MATCH (:OEM {id: $oem})-[:OEM_OWNS_BRAND]->(:Brand)-[:BRAND_HAS_PRODUCT]->(p:Product)
OPTIONAL MATCH (p)-[:PRODUCT_BELONGS_TO_CATEGORY]->(c:VehicleCategory)
OPTIONAL MATCH (p)-[:PRODUCT_USES_TECHNOLOGY]->(t:Technology)
OPTIONAL MATCH (p)-[:PRODUCT_TARGETS_SEGMENT]->(s:MarketSegment)
RETURN count(DISTINCT p) AS products,
       collect(DISTINCT c.name) AS categories,
       collect(DISTINCT t.name) AS technologies,
       collect(DISTINCT s.name) AS segments
"""

```
