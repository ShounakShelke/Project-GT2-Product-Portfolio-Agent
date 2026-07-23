# test_answer_quality.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\tests\test_answer_quality.py`

## Imports
- `pytest`
- `services.response_generator`
- `services.self_checker`

## Classes

## Functions
- `test_response_generator_formatting`
- `test_self_checker_rejects_poor_answer`
- `test_self_checker_accepts_good_answer`

## Source Code
```python
import pytest
from services.response_generator import ResponseGenerator
from services.self_checker import SelfChecker

def test_response_generator_formatting():
    rg = ResponseGenerator()
    query = "What is the payload of Tata Ace?"
    entities = {'products': ['Tata Ace']}
    intent = "specification_query"
    reasoning = {'steps': ["Identified intent", "Found payload data"]}
    contexts = [{'content': 'Tata Ace has a payload of 750kg.', 'source': 'Brochure'}]
    template = "Specification Sheet"
    
    prompt = rg.generate_prompt(query, entities, intent, reasoning, contexts, template)
    
    assert "Tata Ace" in prompt
    assert "Specification Sheet" in prompt
    assert "750kg" in prompt

def test_self_checker_rejects_poor_answer():
    checker = SelfChecker()
    bad_answer = "Tata Ace is a good truck."
    result = checker.verify("What is the payload?", bad_answer, [])
    
    assert not result['passed']
    assert "Missing required template sections" in result['issues'][0] or "too short" in result['issues'][0]

def test_self_checker_accepts_good_answer():
    checker = SelfChecker()
    good_answer = "Summary: Tata Ace has a payload of 750kg.\nDetailed Analysis: ...\nSources: Brochure\nRecommendations: ..."
    result = checker.verify("What is the payload?", good_answer, [])
    
    assert result['passed']

```
