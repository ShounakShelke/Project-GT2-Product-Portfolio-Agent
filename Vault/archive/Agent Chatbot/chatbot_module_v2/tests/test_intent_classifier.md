# test_intent_classifier.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_intent_classifier.py`

## Imports
- `pytest`
- `services.intent_classifier`

## Classes

## Functions
- `test_intent_classification`

## Source Code
```python
import pytest
from services.intent_classifier import IntentClassifier

def test_intent_classification():
    classifier = IntentClassifier()
    
    assert classifier.classify("tell me every product of tata motors cv") == "list_products"
    assert classifier.classify("list all products of eicher") == "list_products"
    assert classifier.classify("compare ace gold and dost+") == "product_comparison"
    assert classifier.classify("what is the payload of intra v50") == "specification_query"
    assert classifier.classify("show competitors of omega seiki") == "market_query"
    assert classifier.classify("best electric buses in india") == "recommendation_query"
    assert classifier.classify("about tata motors") == "oem_information"
    assert classifier.classify("what is ace gold") == "product_details"
    assert classifier.classify("hello there") == "unknown"

```
