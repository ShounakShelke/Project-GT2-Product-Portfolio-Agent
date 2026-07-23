# answer_planner.py

**Path:** `apps\backend\Chatbot_v2\services\answer_planner.py`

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
        if intent == "portfolio_query":
            return "Hierarchical list (Category -> Product)"
        elif intent == "specification_query":
            return "Technical fact sheet (table)"
        elif intent == "product_comparison":
            return "Side-by-side table + recommendation"
        elif intent == "market_information":
            return "Ranking table + key takeaways"
        elif intent == "recommendation_query":
            return "Recommended product + pros/cons"
        elif intent == "deep_research_query":
            return "Comprehensive multi-section research report"
        elif intent == "general_question":
            return "Direct LLM answer, no DB lookup"
        elif intent == "comparison":
            return "Side-by-side table + recommendation"
        elif intent == "recommendation":
            return "Recommended product + pros/cons"
        elif intent == "market_analysis":
            return "Ranking table + key takeaways"
        else:
            return "List"

```
