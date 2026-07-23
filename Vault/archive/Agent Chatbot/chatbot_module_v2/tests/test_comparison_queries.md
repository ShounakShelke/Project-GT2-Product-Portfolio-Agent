# test_comparison_queries.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_comparison_queries.py`

## Imports
- `pytest`
- `unittest.mock`
- `pipelines.rag_pipeline`

## Classes

## Functions
- `test_comparison_query_bypasses_llm`
- `side_effect_find_vehicle`

## Source Code
```python
import pytest
from unittest.mock import patch
from pipelines.rag_pipeline import RAGPipeline

def test_comparison_query_bypasses_llm():
    pipeline = RAGPipeline()
    
    mock_vehicles = [
        {"name": "Ace Gold", "specifications": {"payload": "710 kg", "power": "20 HP"}},
        {"name": "Dost+", "specifications": {"payload": "1500 kg", "power": "80 HP"}}
    ]
    
    def side_effect_find_vehicle(name):
        for v in mock_vehicles:
            if name.lower() == v["name"].lower():
                return v
        return None
        
    with patch.object(pipeline.json_kg, 'find_vehicle', side_effect=side_effect_find_vehicle):
        response = pipeline.generate_response("compare ace gold and dost+")
        
        assert "Product Comparison" in response
        assert "| **Payload** |" in response
        assert "710 kg" in response
        assert "1500 kg" in response
        assert "Dost+" in response
    
    # Verify formatter was NOT called
    with patch.object(pipeline.formatter, 'format_report') as mock_formatter:
        pipeline.generate_response("compare ace gold and dost+")
        mock_formatter.assert_not_called()

```
