from dataclasses import dataclass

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


class KnowledgeGraphService:
    def build(self, products: list[ExtractedProduct]) -> tuple[list[GraphEntity], list[GraphRelationship]]:
        entities: dict[str, GraphEntity] = {}
        relationships: list[GraphRelationship] = []

        def add(entity_type: str, name: str) -> str:
            key = f"{entity_type}:{name}".lower()
            entities[key] = GraphEntity(entity_type=entity_type, name=name, key=key)
            return key

        for product in products:
            oem_key = add("OEM", product.manufacturer)
            vehicle_key = add("Vehicle", product.product_name)
            relationships.append(self._rel(oem_key, "owns", vehicle_key, product.source_url, product.extraction_evidence_weight))

            segment_key = add("Market Segment", product.category)
            relationships.append(self._rel(vehicle_key, "belongs_to", segment_key, product.source_url, product.extraction_evidence_weight))

            source_key = add("Source", product.source_url)
            relationships.append(self._rel(vehicle_key, "supported_by", source_key, product.source_url, product.extraction_evidence_weight))

            for use_case in product.use_cases:
                use_case_key = add("Use Case", use_case)
                relationships.append(self._rel(vehicle_key, "supports", use_case_key, product.source_url, product.extraction_evidence_weight))

            field_map = {
                "Battery Capacity": "Battery",
                "Powertrain": "Powertrain",
                "Range": "Range",
                "Charging": "Charging System",
                "Payload": "Payload",
                "GVW/GTW": "GVW",
                "GVW": "GVW",
                "GCW": "GVW",
                "Price": "Price",
                "Image": "Image",
                "Brochure": "Brochure",
                "Upcoming Model": "Upcoming Model",
            }
            for label, entity_type in field_map.items():
                fact = product.attributes.get(label)
                if not fact or fact.verification_status == VerificationStatus.REJECT:
                    continue
                object_key = add(entity_type, fact.value)
                relationship = "uses" if entity_type in {"Battery", "Powertrain", "Charging System"} else "has"
                if entity_type in {"Image", "Brochure", "Source"}:
                    relationship = "links_to"
                relationships.append(self._rel(vehicle_key, relationship, object_key, fact.source, fact.evidence_weight))

        return list(entities.values()), relationships

    def context(self, products: list[ExtractedProduct]) -> list[str]:
        _, relationships = self.build(products)
        return [f"{rel.subject_key} {rel.relationship} {rel.object_key}" for rel in relationships]

    def _rel(self, subject: str, relationship: str, object_key: str, source_url: str, evidence_weight: int) -> GraphRelationship:
        return GraphRelationship(
            subject_key=subject,
            relationship=relationship,
            object_key=object_key,
            source_url=source_url,
            evidence_weight=evidence_weight,
        )

