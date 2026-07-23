import pytest
from services.reasoning_engine import ReasoningEngine

def test_comparison_reasoning():
    engine = ReasoningEngine()
    query = "Compare Tata Ace Gold with Dost+"
    entities = {'products': ['Tata Ace Gold', 'Dost+']}
    contexts = [
        {'content': 'Tata Ace Gold payload is 710kg', 'source': 'Web', 'fact_confidence_score': 0.9},
        {'content': 'Dost+ payload is 1500kg', 'source': 'Brochure', 'fact_confidence_score': 0.95}
    ]
    
    result = engine.reason("comparison", query, entities, contexts)
    
    assert result['intent'] == "comparison"
    assert "Tata Ace Gold" in result['steps'][1]
    assert "Dost+" in result['steps'][1]
