# knowledge_graph.py

**Path:** `apps\backend\app\services\knowledge_graph.py`

## Imports
- `dataclasses`
- `typing`
- `app.schemas.enums`
- `app.schemas.research`
- `re`

## Classes
- `GraphEntity`
- `GraphRelationship`
- `KnowledgeGraphService`

## Functions
- `build`
- `context`
- `competitor_context`
- `application_context`
- `_split_competitors`
- `_rel`
- `add`
- `rel`

## Source Code
```python
from dataclasses import dataclass
from typing import Any
from app.schemas.enums import VerificationStatus
from app.schemas.research import ExtractedProduct


@dataclass(frozen=True)
class GraphEntity:
    entity_type: str
    name: str
    key: str


@dataclass(frozen=True)
class GraphRelationship:
    subject_key: str
    relationship: str
    object_key: str
    source_url: str
    evidence_weight: int


# Vehicle-intelligence node types (Phase-4/5)
VALID_NODE_TYPES = {
    "OEM",
    "Vehicle",
    "Variant",
    "Category",
    "Application",
    "Industry",
    "Powertrain",
    "Competitor",
    "Source",
}

# Powertrain field aliases to detect powertrain node type
POWERTRAIN_LABELS = {
    "Powertrain",
    "Engine",
    "Battery Capacity",
    "Battery",
    "Range",
    "Charging",
}

# Application-related field labels
APPLICATION_LABELS = {"Primary Application", "Secondary Application", "Use Cases"}

# Competitor-related field labels
COMPETITOR_LABELS = {"Competitors", "Direct Competitors"}

# Industry labels
INDUSTRY_LABELS = {"Target Industry", "Industry"}

# Pricing/variant labels that build Source nodes
PRICE_LABELS = {"Price", "Ex-Showroom Price", "Market Price", "Variant Pricing"}


class KnowledgeGraphService:
    """Vehicle-intelligence knowledge graph service (Phase-4/5).

    Node types: OEM, Vehicle, Variant, Category, Application,
                Industry, Powertrain, Competitor, Source.

    Key relationships:
      OEM -> manufactures -> Vehicle
      Vehicle -> has_variant -> Variant
      Vehicle -> competes_with -> Vehicle (Competitor node)
      Vehicle -> used_for -> Application
      Vehicle -> serves -> Industry
      Vehicle -> powered_by -> Powertrain
      Vehicle -> has_source -> Source
      Vehicle -> belongs_to -> Category
    """

    def build(
        self, products: list[ExtractedProduct]
    ) -> tuple[list[GraphEntity], list[GraphRelationship]]:
        entities: dict[str, GraphEntity] = {}
        relationships: list[GraphRelationship] = []

        def add(entity_type: str, name: str) -> str:
            if entity_type not in VALID_NODE_TYPES:
                entity_type = "Vehicle"  # safe fallback
            key = f"{entity_type}:{name}".lower().strip()
            if key not in entities:
                entities[key] = GraphEntity(entity_type=entity_type, name=name, key=key)
            return key

        def rel(
            subject: str,
            relationship: str,
            obj: str,
            source_url: str,
            weight: int,
        ) -> None:
            relationships.append(
                GraphRelationship(
                    subject_key=subject,
                    relationship=relationship,
                    object_key=obj,
                    source_url=source_url or "",
                    evidence_weight=weight,
                )
            )

        for product in products:
            src = product.source_url or ""
            w = product.extraction_evidence_weight

            # ── Core vehicle node ──────────────────────────────────────────
            oem_key = add("OEM", product.manufacturer)
            vehicle_key = add("Vehicle", product.product_name)
            rel(oem_key, "manufactures", vehicle_key, src, w)
            rel(oem_key, "owns", vehicle_key, src, w)

            # ── Category ──────────────────────────────────────────────────
            if product.category:
                cat_key = add("Category", product.category)
                rel(vehicle_key, "BELONGS_TO", cat_key, src, w)

            # ── Variant (product_name doubles as a variant node) ───────────
            variant_key = add("Variant", product.product_name)
            rel(vehicle_key, "has_variant", variant_key, src, w)

            # ── Source node ───────────────────────────────────────────────
            if src:
                source_key = add("Source", src)
                rel(vehicle_key, "has_source", source_key, src, w)

            # ── Use-case application nodes ────────────────────────────────
            for use_case in product.use_cases:
                uc_key = add("Application", use_case)
                rel(vehicle_key, "used_for", uc_key, src, w)
                rel(vehicle_key, "supports", uc_key, src, w)

            # ── Attribute-level nodes ─────────────────────────────────────
            for label, fact in product.attributes.items():
                if (
                    not fact
                    or not fact.value
                    or fact.value == "REJECT"
                    or fact.verification_status == VerificationStatus.REJECT
                ):
                    continue

                fact_src = fact.source or src
                fact_w = fact.evidence_weight

                # Application nodes (Primary/Secondary Application)
                if label in APPLICATION_LABELS:
                    app_key = add("Application", fact.value)
                    rel(vehicle_key, "used_for", app_key, fact_src, fact_w)

                # Industry nodes
                elif label in INDUSTRY_LABELS:
                    ind_key = add("Industry", fact.value)
                    rel(vehicle_key, "serves", ind_key, fact_src, fact_w)

                # Powertrain node
                elif label in POWERTRAIN_LABELS:
                    pt_key = add("Powertrain", fact.value)
                    rel(vehicle_key, "powered_by", pt_key, fact_src, fact_w)

                # Competitor nodes — creates Vehicle <-> Vehicle edges
                elif label in COMPETITOR_LABELS:
                    for competitor_name in self._split_competitors(fact.value):
                        comp_key = add("Competitor", competitor_name)
                        rel(vehicle_key, "COMPETES_WITH", comp_key, fact_src, fact_w)
                        rel(vehicle_key, "SIMILAR_TO", comp_key, fact_src, fact_w)
                        rel(vehicle_key, "ALTERNATIVE_TO", comp_key, fact_src, fact_w)

                # Source nodes from pricing evidence
                elif label in PRICE_LABELS and fact_src:
                    price_src_key = add("Source", fact_src)
                    rel(vehicle_key, "has_source", price_src_key, fact_src, fact_w)

                # Generic "has" relationship for other verified facts
                else:
                    # Only index high-value structured facts to keep graph lean
                    if fact_w >= 70 and fact_src:
                        obj_key = add("Source", fact_src)
                        rel(vehicle_key, "has_source", obj_key, fact_src, fact_w)

        return list(entities.values()), relationships

    def context(self, products: list[ExtractedProduct]) -> list[str]:
        """Return human-readable relationship strings for retrieval context."""
        _, relationships = self.build(products)
        return [f"{rel.subject_key} {rel.relationship} {rel.object_key}" for rel in relationships]

    def competitor_context(self, products: list[ExtractedProduct]) -> dict[str, list[str]]:
        """Return {vehicle_key: [competitor names]} map for competitive analysis."""
        _, relationships = self.build(products)
        result: dict[str, list[str]] = {}
        for rel in relationships:
            if rel.relationship == "competes_with":
                result.setdefault(rel.subject_key, []).append(rel.object_key)
        return result

    def application_context(self, products: list[ExtractedProduct]) -> dict[str, list[str]]:
        """Return {vehicle_key: [application names]} map for fleet planning."""
        _, relationships = self.build(products)
        result: dict[str, list[str]] = {}
        for rel in relationships:
            if rel.relationship == "used_for":
                result.setdefault(rel.subject_key, []).append(rel.object_key)
        return result

    def _split_competitors(self, value: str) -> list[str]:
        """Split a comma/semicolon-separated competitor string into names."""
        import re

        parts = re.split(r"[,;|]+", value)
        return [part.strip() for part in parts if part.strip() and len(part.strip()) > 2]

    def _rel(
        self,
        subject: str,
        relationship: str,
        object_key: str,
        source_url: str,
        evidence_weight: int,
    ) -> GraphRelationship:
        return GraphRelationship(
            subject_key=subject,
            relationship=relationship,
            object_key=object_key,
            source_url=source_url,
            evidence_weight=evidence_weight,
        )

    async def upsert_to_db(
        self,
        entities: list[GraphEntity],
        relationships: list[GraphRelationship],
        graph_service: Any,
    ) -> None:
        """Upsert entities and relationships to Neo4j using MERGE to avoid duplicates."""
        statements = []

        # 1. Upsert Entities
        for entity in entities:
            cypher = f"""
            MERGE (n:`{entity.entity_type}` {{key: $key}})
            SET n.name = $name, n.last_updated = datetime()
            """
            statements.append((cypher, {"key": entity.key, "name": entity.name}))

        # 2. Upsert Relationships
        for rel in relationships:
            cypher = f"""
            MATCH (a {{key: $subject_key}})
            MATCH (b {{key: $object_key}})
            MERGE (a)-[r:`{rel.relationship}`]->(b)
            SET r.source_url = $source_url, r.evidence_weight = $evidence_weight, r.last_updated = datetime()
            """
            statements.append(
                (
                    cypher,
                    {
                        "subject_key": rel.subject_key,
                        "object_key": rel.object_key,
                        "source_url": rel.source_url,
                        "evidence_weight": rel.evidence_weight,
                    },
                )
            )

        if statements:
            # Execute in batches if large, or all in one transaction
            await graph_service.execute_in_transaction(statements)

```
