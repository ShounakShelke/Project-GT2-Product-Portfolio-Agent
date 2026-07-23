# answer_planner.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\answer_planner.py`

## Imports
- `typing`

## Classes
- `AnswerPlanner`

## Functions
- `plan_answer`

## Source Code
```python
from typing import Dict, Any

class AnswerPlanner:
    """
    Determines what type of answer should be generated.
    Templates: List, Comparison Table, Recommendation Report, Portfolio Analysis, Specification Sheet, Market Report, Executive Summary
    """
    
    def plan_answer(self, intent: str, reasoning: Dict[str, Any]) -> str:
        """
        Returns the name of the template to use.
        """
        if intent == 'comparison':
            return 'Comparison Table'
        elif intent == 'recommendation':
            return 'Recommendation Report'
        elif intent == 'portfolio_analysis':
            return 'Portfolio Analysis'
        elif intent == 'specification_query':
            return 'Specification Sheet'
        elif intent == 'market_analysis':
            return 'Market Report'
        elif intent == 'complex_query':
            return 'Executive Summary'
        else:
            return 'List'

```
