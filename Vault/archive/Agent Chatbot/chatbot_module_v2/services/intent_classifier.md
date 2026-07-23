# intent_classifier.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\intent_classifier.py`

## Imports
- `re`

## Classes
- `IntentClassifier`

## Functions
- `__init__`
- `classify`

## Source Code
```python
import re

class IntentClassifier:
    def __init__(self):
        # Basic keyword/regex based intent classification for the requested intents
        self.intent_patterns = {
            "list_products": r"\b(every|all|list|show|what are the)\b.*\b(product|products|vehicle|vehicles|truck|trucks|bus|buses)\b",
            "product_comparison": r"\b(compare|vs|versus|difference)\b",
            "specification_query": r"\b(payload|engine|power|torque|gvw|mileage|capacity|specification|specs|weight)\b",
            "market_query": r"\b(market|competitor|competitors|sales|share)\b",
            "pricing_query": r"\b(price|cost|lakh|crore|expensive|cheap|affordable)\b",
            "recommendation_query": r"\b(best|recommend|suggest|top)\b",
            "dealer_query": r"\b(dealer|dealership|showroom|buy|near me)\b",
            "brochure_query": r"\b(brochure|download|pdf)\b",
            "oem_information": r"\b(about|who is|headquarters|ceo)\b",
            "product_details": r"\b(details|tell me about|what is)\b"
        }

    def classify(self, query: str) -> str:
        query_lower = query.lower()
        
        # Check comparison first, as it's very specific
        if re.search(self.intent_patterns["product_comparison"], query_lower):
            return "product_comparison"
            
        for intent, pattern in self.intent_patterns.items():
            if intent != "product_comparison" and re.search(pattern, query_lower):
                return intent
                
        # If no specific intent is found, but it mentions a brand/vehicle without other context,
        # it might just be asking for details. We fallback to unknown if completely unsure.
        return "unknown"

```
