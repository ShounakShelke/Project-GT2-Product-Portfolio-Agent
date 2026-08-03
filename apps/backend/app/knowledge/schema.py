"""
Neo4j Schema definitions and enforcement for GT2.
"""

from typing import List, Dict

NODE_LABELS: List[str] = [
    "OEM", "Product", "Category", "FuelType", "Market", 
    "Region", "Dealer", "Competitor", "Specification", 
    "Application", "CustomerSegment", "Document", "Source", 
    "Technology", "Regulation", "Component", "Supplier", "Feature"
]

RELATIONSHIPS: List[str] = [
    "MANUFACTURES", "BELONGS_TO", "USES_FUEL", "COMPETES_WITH",
    "LOCATED_IN", "HAS_SPEC", "REFERENCES", "TARGETS_MARKET"
]

CONSTRAINTS: List[str] = [
    "CREATE CONSTRAINT oem_id IF NOT EXISTS FOR (n:OEM) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT product_id IF NOT EXISTS FOR (n:Product) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT document_id IF NOT EXISTS FOR (n:Document) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT dealer_id IF NOT EXISTS FOR (n:Dealer) REQUIRE n.id IS UNIQUE",
]

INDEXES: List[str] = [
    "CREATE INDEX product_name IF NOT EXISTS FOR (n:Product) ON (n.name)",
    "CREATE INDEX dealer_city IF NOT EXISTS FOR (n:Dealer) ON (n.city)",
    "CREATE INDEX category_name IF NOT EXISTS FOR (n:Category) ON (n.name)",
]

async def enforce_schema(driver) -> None:
    """
    Apply constraints and indexes to the Neo4j database.
    """
    async with driver.session() as session:
        for constraint in CONSTRAINTS:
            await session.run(constraint)
        for index in INDEXES:
            await session.run(index)
