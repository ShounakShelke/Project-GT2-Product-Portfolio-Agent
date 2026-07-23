# json_kg_service.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\json_kg_service.py`

## Imports
- `json`
- `os`
- `app.logger`

## Classes
- `JsonKnowledgeGraphService`

## Functions
- `__init__`
- `load_aliases`
- `normalize_entity`
- `fuzzy_match_entity`
- `load`
- `save`
- `search`
- `semantic_search`
- `get_vehicle`
- `get_oem`
- `find_oem`
- `find_vehicle`
- `find_products_by_oem`
- `find_by_category`
- `find_specification`
- `fuzzy_search`
- `update`

## Source Code
```python
import json
import os
from app.logger import get_logger

logger = get_logger(__name__)

class JsonKnowledgeGraphService:
    def __init__(self, file_path="data/Company_Product_Details_KG.json"):
        self.file_path = file_path
        self.kg_data = {}
        self.aliases = {}
        self.load()
        self.load_aliases()

    def load_aliases(self):
        alias_path = "data/entity_aliases.json"
        if os.path.exists(alias_path):
            with open(alias_path, "r", encoding="utf-8") as f:
                self.aliases = json.load(f)
        else:
            self.aliases = {}

    def normalize_entity(self, entity_name: str) -> str:
        entity_lower = entity_name.lower().strip()
        for canonical, alias_list in self.aliases.items():
            if entity_lower == canonical.lower():
                return canonical
            for alias in alias_list:
                if entity_lower == alias.lower():
                    return canonical
        return entity_name

    def fuzzy_match_entity(self, entity_name: str, target_name: str) -> bool:
        if not entity_name or not target_name:
            return False
        norm_entity = self.normalize_entity(entity_name).lower()
        norm_target = self.normalize_entity(target_name).lower()
        return norm_entity in norm_target or norm_target in norm_entity

    def load(self):
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, "r", encoding="utf-8") as f:
                    self.kg_data = json.load(f)
                logger.info("JSON Knowledge Graph loaded successfully.")
            else:
                logger.warning(f"JSON file {self.file_path} not found. Starting with empty KG.")
                self.kg_data = {"oems": [], "products": []}
        except Exception as e:
            logger.error("Failed to load JSON Knowledge Graph", exc_info=True)
            self.kg_data = {"oems": [], "products": []}

    def save(self):
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.kg_data, f, indent=4)
            logger.info("JSON Knowledge Graph saved successfully.")
        except Exception as e:
            logger.error("Failed to save JSON Knowledge Graph", exc_info=True)

    def search(self, query):
        """Exact or substring match search."""
        results = []
        query_lower = query.lower()
        # Very simple mock search implementation
        for oem in self.kg_data.get("oems", []):
            if query_lower in oem.get("name", "").lower():
                results.append({"type": "oem", "data": oem})
        for product in self.kg_data.get("products", []):
            if query_lower in product.get("name", "").lower() or query_lower in product.get("description", "").lower():
                results.append({"type": "product", "data": product})
        return results

    def semantic_search(self, query):
        """Mock semantic search over JSON."""
        # In reality, this might use embeddings. For JSON mode, we'll return search.
        return self.search(query)

    def get_vehicle(self, vehicle_id):
        for product in self.kg_data.get("products", []):
            if product.get("id") == vehicle_id or product.get("name") == vehicle_id:
                return product
        return None

    def get_oem(self, oem_id):
        for oem in self.kg_data.get("oems", []):
            if oem.get("id") == oem_id or oem.get("name") == oem_id:
                return oem
        return None

    def find_oem(self, oem_name: str):
        oem_name_lower = oem_name.lower()
        for oem in self.kg_data.get("oems", []):
            if oem_name_lower in oem.get("name", "").lower():
                return oem
        return None

    def find_vehicle(self, vehicle_name: str):
        vehicle_name_lower = vehicle_name.lower()
        for product in self.kg_data.get("products", []):
            if vehicle_name_lower in product.get("name", "").lower():
                return product
        return None

    def find_products_by_oem(self, oem_name: str):
        normalized_oem = self.normalize_entity(oem_name)
        logger.info(f"Matched OEM: {normalized_oem} for query: {oem_name}")
        
        # Check if the dictionary has OEM directly
        if normalized_oem in self.kg_data and "vehicles" in self.kg_data[normalized_oem]:
            vehicles = self.kg_data[normalized_oem]["vehicles"]
            logger.info(f"Products count: {len(vehicles)}")
            logger.info(f"Exact JSON path used: self.kg_data['{normalized_oem}']['vehicles']")
            return vehicles

        # Fallback to searching the products list
        results = []
        for product in self.kg_data.get("products", []):
            if self.fuzzy_match_entity(oem_name, product.get("oem", "")) or \
               self.fuzzy_match_entity(oem_name, product.get("manufacturer", "")):
                results.append(product)
        logger.info(f"Products count: {len(results)}")
        return results

    def find_by_category(self, category: str):
        category_lower = category.lower()
        results = []
        for product in self.kg_data.get("products", []):
            if category_lower in product.get("category", "").lower():
                results.append(product)
        return results

    def find_specification(self, vehicle_name: str, spec_name: str):
        vehicle = self.find_vehicle(vehicle_name)
        if vehicle and "specifications" in vehicle:
            for k, v in vehicle["specifications"].items():
                if spec_name.lower() in k.lower():
                    return {k: v}
        return None

    def fuzzy_search(self, query: str):
        return self.search(query)

    def update(self, item_type, item_data):
        if item_type not in ["oems", "products"]:
            logger.warning(f"Invalid item type {item_type} for update.")
            return False
            
        # Check if exists to update, else append
        item_id = item_data.get("id") or item_data.get("name")
        for i, item in enumerate(self.kg_data.get(item_type, [])):
            if item.get("id") == item_id or item.get("name") == item_id:
                self.kg_data[item_type][i] = item_data
                self.save()
                return True
                
        self.kg_data.setdefault(item_type, []).append(item_data)
        self.save()
        return True

```
