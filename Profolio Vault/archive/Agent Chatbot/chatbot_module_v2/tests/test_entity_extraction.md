# test_entity_extraction.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_entity_extraction.py`

## Imports
- `pytest`
- `services.entity_extractor`

## Classes

## Functions
- `test_entity_extraction`

## Source Code
```python
import pytest
from services.entity_extractor import EntityExtractor

def test_entity_extraction():
    extractor = EntityExtractor()
    
    # Test OEM resolution
    entities1 = extractor.extract_entities("tell me every product of tata motors cv")
    assert "TATA MOTORS COMMERCIAL VEHICLES" in entities1["OEM"]
    
    entities2 = extractor.extract_entities("what does tml sell")
    assert "TATA MOTORS COMMERCIAL VEHICLES" in entities2["OEM"]
    
    entities3 = extractor.extract_entities("list all products of eicher")
    assert "EICHER MOTORS" in entities3["OEM"]
    
    # Test Vehicle extraction
    entities4 = extractor.extract_entities("compare ace gold and dost+")
    assert "Ace Gold" in entities4["Vehicle"]
    assert "Dost+" in entities4["Vehicle"]
    
    # Test Category extraction
    entities5 = extractor.extract_entities("show all tata tipper trucks")
    assert "TATA MOTORS COMMERCIAL VEHICLES" in entities5["OEM"]
    assert "TIPPER" in entities5["Category"]

```
