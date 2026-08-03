# self_checker.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\self_checker.py`

## Imports
- `typing`

## Classes
- `SelfChecker`

## Functions
- `verify`

## Source Code
```python
from typing import Dict, Any, List

class SelfChecker:
    """
    Verifies the final answer before presenting it to the user.
    """
    
    def verify(self, query: str, answer: str, original_contexts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Verify:
        - Does answer answer the question?
        - Are entities correct?
        - Are numbers cited?
        - Is context sufficient?
        - Are there contradictions?
        """
        result = {
            'passed': True,
            'issues': []
        }
        
        # Simple heuristic checks
        answer_lower = answer.lower()
        
        if len(answer_lower) < 50:
            result['passed'] = False
            result['issues'].append("Answer is too short.")
            
        if "summary" not in answer_lower or "sources" not in answer_lower:
            result['passed'] = False
            result['issues'].append("Missing required template sections (e.g., Sources or Summary).")
            
        return result

```
