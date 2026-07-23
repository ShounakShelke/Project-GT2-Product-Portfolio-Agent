# fact_validator.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\fact_validator.py`

## Imports
- `typing`

## Classes
- `FactValidator`

## Functions
- `validate_facts`

## Source Code
```python
from typing import List, Dict, Any

class FactValidator:
    """
    Validates facts and assigns a confidence score.
    Requires minimum 2 sources for high confidence.
    """
    
    def validate_facts(self, facts_or_contexts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        validated = []
        
        for item in facts_or_contexts:
            # item could be a fact extraction or a context block
            validated_item = item.copy()
            
            sources = item.get('sources', [])
            if isinstance(sources, str):
                sources = [sources]
            
            # Remove duplicate sources
            unique_sources = list(set(sources))
            validated_item['sources'] = unique_sources
            
            num_sources = len(unique_sources)
            
            if num_sources >= 2:
                validated_item['fact_confidence_score'] = 0.95
                validated_item['fact_confidence_label'] = 'High'
            elif num_sources == 1:
                validated_item['fact_confidence_score'] = 0.70
                validated_item['fact_confidence_label'] = 'Medium'
            else:
                validated_item['fact_confidence_score'] = 0.40
                validated_item['fact_confidence_label'] = 'Low'
                
            validated.append(validated_item)
            
        return validated

```
