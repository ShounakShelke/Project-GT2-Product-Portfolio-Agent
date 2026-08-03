# test_reasoning.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_reasoning.py`

## Imports
- `pytest`
- `services.reasoning_engine`

## Classes

## Functions
- `test_portfolio_reasoning`

## Source Code
```python
import pytest
from services.reasoning_engine import ReasoningEngine

def test_portfolio_reasoning():
    engine = ReasoningEngine()
    query = "What are the strengths of Tata Motors EV portfolio?"
    entities = {'oems': ['Tata Motors'], 'products': []}
    contexts = [{'content': 'Tata dominates the EV truck segment.', 'source': 'Market Report'}]
    
    result = engine.reason("portfolio_analysis", query, entities, contexts)
    
    assert result['intent'] == "portfolio_analysis"
    assert "portfolio analysis intent" in result['steps'][0]

```
