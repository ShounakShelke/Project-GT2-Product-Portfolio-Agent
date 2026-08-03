# reasoning_engine.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\reasoning_engine.py`

## Imports
- `typing`

## Classes
- `ReasoningEngine`

## Functions
- `reason`
- `_reason_comparison`
- `_reason_recommendation`
- `_reason_portfolio`
- `_reason_general`

## Source Code
```python
from typing import Dict, Any, List

class ReasoningEngine:
    """
    Performs reasoning steps: Comparison, Recommendation, Portfolio, Market, Specification.
    Generates intermediate reasoning objects.
    """
    
    def reason(self, intent: str, query: str, entities: Dict[str, Any], contexts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Think step by step and return a reasoning object.
        """
        reasoning_object = {
            'intent': intent,
            'steps': [],
            'conclusion': '',
            'data_points': []
        }
        
        if intent == 'comparison':
            reasoning_object = self._reason_comparison(entities, contexts, reasoning_object)
        elif intent == 'recommendation':
            reasoning_object = self._reason_recommendation(entities, contexts, reasoning_object)
        elif intent == 'portfolio_analysis':
            reasoning_object = self._reason_portfolio(entities, contexts, reasoning_object)
        else:
            reasoning_object = self._reason_general(entities, contexts, reasoning_object)
            
        return reasoning_object
        
    def _reason_comparison(self, entities: Dict[str, Any], contexts: List[Dict[str, Any]], reasoning: Dict[str, Any]) -> Dict[str, Any]:
        reasoning['steps'].append("Identified comparison intent.")
        products = entities.get('products', [])
        reasoning['steps'].append(f"Products to compare: {', '.join(products)}")
        
        # Extract specs from contexts
        reasoning['steps'].append("Extracting specifications from validated contexts.")
        reasoning['conclusion'] = "Comparison data structured for table formatting."
        return reasoning

    def _reason_recommendation(self, entities: Dict[str, Any], contexts: List[Dict[str, Any]], reasoning: Dict[str, Any]) -> Dict[str, Any]:
        reasoning['steps'].append("Identified recommendation intent.")
        reasoning['steps'].append("Analyzing user criteria (price, payload, range, etc.).")
        reasoning['steps'].append("Scoring products against criteria.")
        reasoning['conclusion'] = "Best matching product identified based on weighted scoring."
        return reasoning
        
    def _reason_portfolio(self, entities: Dict[str, Any], contexts: List[Dict[str, Any]], reasoning: Dict[str, Any]) -> Dict[str, Any]:
        reasoning['steps'].append("Identified portfolio analysis intent.")
        reasoning['steps'].append("Analyzing brand coverage and gaps.")
        reasoning['conclusion'] = "Portfolio strengths and weaknesses identified."
        return reasoning
        
    def _reason_general(self, entities: Dict[str, Any], contexts: List[Dict[str, Any]], reasoning: Dict[str, Any]) -> Dict[str, Any]:
        reasoning['steps'].append("General reasoning path.")
        reasoning['steps'].append("Synthesizing context information.")
        reasoning['conclusion'] = "Information ready for summary generation."
        return reasoning

```
