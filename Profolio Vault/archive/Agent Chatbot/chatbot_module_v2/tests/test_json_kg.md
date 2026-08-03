# test_json_kg.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_json_kg.py`

## Imports
- `pytest`
- `services.json_kg_service`
- `json`

## Classes

## Functions
- `kg_service`
- `test_find_products_by_tata`
- `test_find_products_fallback`

## Source Code
```python
import pytest
from services.json_kg_service import JsonKnowledgeGraphService

@pytest.fixture
def kg_service(tmp_path):
    # Mock data to simulate JSON containing TATA vehicles and general products list
    mock_data = {
        "TATA MOTORS COMMERCIAL VEHICLES": {
            "vehicles": [
                {"name": "Ace Gold", "type": "Mini Truck"},
                {"name": "Intra V50", "type": "Pickup"}
            ]
        },
        "products": [
            {"name": "Eicher Pro", "oem": "Eicher Trucks and Buses"},
            {"name": "Some Random Tata", "manufacturer": "Tata Motors"}
        ]
    }
    
    import json
    data_file = tmp_path / "mock_kg.json"
    with open(data_file, "w") as f:
        json.dump(mock_data, f)
        
    service = JsonKnowledgeGraphService(file_path=str(data_file))
    # inject mock data explicitly in case loading is different
    service.kg_data = mock_data
    
    # ensure aliases are set (usually loaded from entity_aliases.json)
    service.aliases = {
        "TATA MOTORS COMMERCIAL VEHICLES": [
            "tata", "tata motors", "tata cv", "tata motors cv"
        ]
    }
    return service

def test_find_products_by_tata(kg_service):
    queries = [
        "tata",
        "tata motors",
        "tata cv",
        "tata motors cv",
        "TATA MOTORS COMMERCIAL VEHICLES"
    ]
    
    for q in queries:
        products = kg_service.find_products_by_oem(q)
        assert len(products) == 2
        names = [p["name"] for p in products]
        assert "Ace Gold" in names
        assert "Intra V50" in names

def test_find_products_fallback(kg_service):
    # Should fallback to searching products list since eicher isn't an exact key in kg_data root
    products = kg_service.find_products_by_oem("Eicher")
    assert len(products) == 1
    assert products[0]["name"] == "Eicher Pro"

```
