"""
Predefined Cypher query templates for GT2 Knowledge Graph retrieval.
"""

from typing import Dict, List

from app.schemas.enums import QueryType

CYPHER_TEMPLATES: Dict[str, str] = {
    "entity_lookup": """
    MATCH (n)
    WHERE n.name =~ '(?i).*' + $name + '.*' OR n.id = $id
    RETURN n
    """,
    
    "neighbors_1_hop": """
    MATCH (n {id: $id})-[r]-(m)
    RETURN n, r, m
    """,
    
    "neighbors_2_hop": """
    MATCH (n {id: $id})-[r1]-(m1)-[r2]-(m2)
    RETURN n, r1, m1, r2, m2
    """,
    
    "competitor_products": """
    MATCH (p:Product {id: $product_id})-[:COMPETES_WITH]-(c:Product)
    RETURN c
    """,
    
    "products_by_category_fuel": """
    MATCH (p:Product)-[:BELONGS_TO]->(c:Category {name: $category})
    MATCH (p)-[:USES_FUEL]->(f:FuelType {name: $fuel})
    RETURN p
    """,
    
    "dealer_network_by_region": """
    MATCH (d:Dealer)-[:LOCATED_IN]->(r:Region {name: $region})
    RETURN d
    """,
    
    "specifications_aggregation": """
    MATCH (p:Product {id: $product_id})-[:HAS_SPEC]->(s:Specification)
    RETURN s
    """,
    
    "document_search_by_product": """
    MATCH (d:Document)-[:REFERENCES]->(p:Product {id: $product_id})
    RETURN d
    """,

    "query_text_lookup": """
    MATCH (n)
    WHERE (n.name IS NOT NULL AND toLower(toString(n.name)) CONTAINS toLower($query))
       OR (n.description IS NOT NULL AND toLower(toString(n.description)) CONTAINS toLower($query))
       OR (n.oem IS NOT NULL AND toLower(toString(n.oem)) CONTAINS toLower($query))
       OR (n.manufacturer IS NOT NULL AND toLower(toString(n.manufacturer)) CONTAINS toLower($query))
    RETURN n
    LIMIT 25
    """,

    "product_profile_by_name": """
    MATCH (p)
    WHERE (p.name IS NOT NULL AND toLower(toString(p.name)) CONTAINS toLower($product))
       OR (p.description IS NOT NULL AND toLower(toString(p.description)) CONTAINS toLower($product))
    OPTIONAL MATCH (p)-[r]-(m)
    RETURN p, collect({relationship: type(r), node: properties(m)}) AS related
    LIMIT 10
    """,

    "portfolio_by_oem": """
    MATCH (o)
    WHERE (o.name IS NOT NULL AND toLower(toString(o.name)) CONTAINS toLower($manufacturer))
       OR (o.oem IS NOT NULL AND toLower(toString(o.oem)) CONTAINS toLower($manufacturer))
       OR (o.manufacturer IS NOT NULL AND toLower(toString(o.manufacturer)) CONTAINS toLower($manufacturer))
    OPTIONAL MATCH (o)-[r]-(p)
    RETURN o, collect({relationship: type(r), product: properties(p)}) AS products
    LIMIT 10
    """,

    "comparison_by_products": """
    MATCH (p)
    WHERE any(name IN $products
              WHERE (p.name IS NOT NULL AND toLower(toString(p.name)) CONTAINS toLower(name))
                 OR (p.description IS NOT NULL AND toLower(toString(p.description)) CONTAINS toLower(name)))
    OPTIONAL MATCH (p)-[r]-(m)
    RETURN p, collect({relationship: type(r), node: properties(m)}) AS related
    LIMIT 20
    """,
}


def get_query(template_name: str) -> str:
    """Retrieve a pre-defined Cypher query template."""
    if template_name not in CYPHER_TEMPLATES:
        raise ValueError(f"Template {template_name} not found")
    return CYPHER_TEMPLATES[template_name]


def templates_for_intent(query_type: QueryType, has_products: bool, has_manufacturers: bool) -> List[str]:
    """Return pre-saved Cypher template keys in the order they should be attempted."""
    if query_type == QueryType.PRODUCT_COMPARISON and has_products:
        return ["comparison_by_products", "query_text_lookup"]
    if query_type in {QueryType.PRODUCT_DETAIL, QueryType.SPECIFICATION_QUERY} and has_products:
        return ["product_profile_by_name", "query_text_lookup"]
    if query_type in {QueryType.PRODUCT_LIST, QueryType.MANUFACTURER_QUERY} and has_manufacturers:
        return ["portfolio_by_oem", "query_text_lookup"]
    return ["query_text_lookup"]
