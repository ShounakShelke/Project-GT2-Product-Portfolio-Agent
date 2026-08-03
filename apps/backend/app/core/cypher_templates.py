from typing import Optional
from app.schemas.enums import QueryType

PREDEFINED_CYPHER_QUERIES = {
    QueryType.PRODUCT_DETAIL: """
        MATCH (p:Product)
        WHERE toLower(p.name) CONTAINS toLower($query) OR toLower(p.model_name) CONTAINS toLower($query)
        OPTIONAL MATCH (p)-[:HAS_SPECIFICATION]->(s:Specification)
        OPTIONAL MATCH (p)-[:MANUFACTURED_BY]->(o:OEM)
        RETURN p, s, o
        LIMIT 5
    """,
    QueryType.PRODUCT_COMPARISON: """
        MATCH (p:Product)
        WHERE toLower(p.name) CONTAINS toLower($query) OR toLower(p.model_name) CONTAINS toLower($query)
        OPTIONAL MATCH (p)-[:HAS_SPECIFICATION]->(s:Specification)
        RETURN p.name AS name, p.model_name AS model, p.price AS price, p.gvw AS gvw, p.payload AS payload, s
        LIMIT 10
    """,
    QueryType.MANUFACTURER_QUERY: """
        MATCH (o:OEM)-[:MANUFACTURES]->(p:Product)
        WHERE toLower(o.name) CONTAINS toLower($query)
        RETURN o, collect(p.name) as products
        LIMIT 10
    """,
    QueryType.SPECIFICATION_QUERY: """
        MATCH (p:Product)-[:HAS_SPECIFICATION]->(s:Specification)
        WHERE toLower(p.name) CONTAINS toLower($query) OR toLower(s.category) CONTAINS toLower($query)
        RETURN p.name, s
        LIMIT 15
    """
}

def get_cypher_template(query_type: QueryType) -> Optional[str]:
    return PREDEFINED_CYPHER_QUERIES.get(query_type)
