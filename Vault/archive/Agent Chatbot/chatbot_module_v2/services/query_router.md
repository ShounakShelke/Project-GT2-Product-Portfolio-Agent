# query_router.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\query_router.py`

## Imports
- `services.json_kg_service`
- `services.sqlite_service`
- `services.neo4j_service`
- `services.vector_service`
- `services.comparison_engine`
- `app.logger`

## Classes
- `QueryRouter`

## Functions
- `__init__`
- `route`
- `_format_product_list`

## Source Code
```python
from services.json_kg_service import JsonKnowledgeGraphService
from services.sqlite_service import SQLiteService
from services.neo4j_service import Neo4jService
from services.vector_service import VectorService
from services.comparison_engine import ComparisonEngine
from app.logger import get_logger

logger = get_logger(__name__)

class QueryRouter:
    def __init__(self, json_kg_service, sqlite_service, neo4j_service, vector_service):
        self.json_kg = json_kg_service
        self.sqlite = sqlite_service
        self.neo4j = neo4j_service
        self.vector = vector_service
        self.comparison_engine = ComparisonEngine()

    def route(self, intent: str, entities: dict):
        logger.info(f"Routing intent: {intent} with entities: {entities}")
        
        # 1. Product List Queries (Bypass LLM)
        if intent == "list_products":
            oems = entities.get("OEM", [])
            categories = entities.get("Category", [])
            
            if oems:
                oem_name = oems[0]
                products = self.json_kg.find_products_by_oem(oem_name)
                if products:
                    return self._format_product_list(oem_name, products), True # True means bypass LLM
            elif categories:
                cat_name = categories[0]
                products = self.json_kg.find_by_category(cat_name)
                if products:
                    return self._format_product_list(f"{cat_name.title()} Category", products), True
            return "No products found for the given criteria.", True

        # 2. Product Comparison (Bypass LLM)
        elif intent == "product_comparison":
            vehicles = entities.get("Vehicle", [])
            if len(vehicles) >= 2:
                products_to_compare = []
                for v in vehicles:
                    prod = self.json_kg.find_vehicle(v)
                    if prod:
                        products_to_compare.append(prod)
                
                if len(products_to_compare) >= 2:
                    return self.comparison_engine.compare(products_to_compare), True
                else:
                    return "Could not find sufficient data for the requested vehicles to compare.", True
            return "Please specify at least two vehicles to compare.", True

        # 3. Product Details
        elif intent == "product_details":
            vehicles = entities.get("Vehicle", [])
            if vehicles:
                v_name = vehicles[0]
                product = self.json_kg.find_vehicle(v_name)
                if product:
                    return {"json_kg": [product]}, False
            # Fallback to vector search if strict KG fails
            return {"vector": self.vector.search(vehicles[0] if vehicles else "product details")}, False

        # 4. Specification Query
        elif intent == "specification_query":
            vehicles = entities.get("Vehicle", [])
            if vehicles:
                v_name = vehicles[0]
                # For simplicity, returning the whole vehicle for LLM to extract spec, or use SQL
                product = self.json_kg.find_vehicle(v_name)
                if product:
                    return {"json_kg": [product]}, False
            return {"sqlite": self.sqlite.search("SELECT * FROM specifications")}, False # Mock fallback

        # 5. Market Queries -> SQL
        elif intent in ["market_query", "pricing_query"]:
            return {"sqlite": self.sqlite.search("SELECT * FROM market_data")}, False

        # 6. Relationship Queries -> Neo4j
        elif intent in ["oem_information", "dealer_query"]:
            oems = entities.get("OEM", [])
            oem_name = oems[0] if oems else "company"
            return {"neo4j": self.neo4j.search(oem_name)}, False

        # 7. Recommendation Queries -> Vector
        elif intent == "recommendation_query":
            return {"vector": self.vector.search("recommendations")}, False

        # Fallback for unknown
        else:
            return {}, False

    def _format_product_list(self, title: str, products: list) -> str:
        # Group by category if possible, else just list
        categories = {}
        for p in products:
            cat = p.get("category", "Other")
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(p.get("name", "Unknown"))
        
        lines = [f"{title} Products\n"]
        for cat, prods in categories.items():
            lines.append(f"{cat}")
            for p in prods:
                lines.append(f"• {p}")
            lines.append("")
        
        return "\n".join(lines).strip()

```
