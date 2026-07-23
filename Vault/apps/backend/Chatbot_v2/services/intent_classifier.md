# intent_classifier.py

**Path:** `apps\backend\Chatbot_v2\services\intent_classifier.py`

## Imports
- `services.llm_manager`
- `app.logger`

## Classes
- `IntentClassifier`

## Functions
- `__init__`
- `classify`

## Source Code
```python
from services.llm_manager import LLMManager
from app.logger import get_logger

logger = get_logger(__name__)


class IntentClassifier:
    def __init__(self):
        self.llm_manager = LLMManager()
        self.SUPPORTED_INTENTS = [
            "portfolio_query",
            "product_comparison",
            "specification_query",
            "recommendation_query",
            "market_information",
            "oem_information",
            "vehicle_information",
            "application_query",
            "variant_query",
            "feature_query",
            "similar_vehicle_query",
            "fleet_query",
            "sustainability_query",
            "technology_query",
            "deep_research_query",
            "general_question",
        ]

    def classify(self, query: str) -> str:
        logger.info(f"Classifying intent for query: {query}")

        system_prompt = (
            "You are an Intent Classification Engine for an OEM Product Portfolio Intelligence Platform. "
            "Your sole task is to categorize the user's query into EXACTLY one of the following intents:\n\n"
            "1. portfolio_query: Requests for complete or category-wise OEM product ranges.\n"
            "2. product_comparison: Comparing two or more vehicles or OEM portfolios.\n"
            "3. specification_query: Requests for technical specs (payload, battery, range, etc.).\n"
            "4. recommendation_query: Asking for the best product for a specific use case.\n"
            "5. market_information: Industry trends, OEM rankings, market insights.\n"
            "6. oem_information: General info about an OEM, its business, or competitors.\n"
            "7. vehicle_information: General overview of a specific vehicle model.\n"
            "8. application_query: Finding vehicles suitable for a specific application (e.g. cold-chain).\n"
            "9. variant_query: Requests for different versions or configurations of a vehicle.\n"
            "10. feature_query: Questions about specific features or technologies in a vehicle.\n"
            "11. similar_vehicle_query: Finding alternatives or similar products to a vehicle.\n"
            "12. fleet_query: Operational recommendations for fleet management or deployment.\n"
            "13. sustainability_query: EV adoption, emissions, and sustainability strategies.\n"
            "14. technology_query: Deep dives into powertrains, telematics, or charging tech.\n"
            "15. deep_research_query: Complex, analytical, multi-OEM strategic questions.\n"
            "16. general_question: Greetings, help requests, or queries that don't fit above.\n\n"
            "STRICT RULES:\n"
            "- Return ONLY the intent name (e.g., 'portfolio_query').\n"
            "- Do not include punctuation, explanations, or quotes.\n"
            "- If unsure, return 'general_question'."
        )

        result, provider = self.llm_manager.generate_response(query, system_prompt=system_prompt)

        if not result:
            return "general_question"

        intent = result.strip().lower()

        # Validation: Ensure the returned intent is in our supported list
        if intent in self.SUPPORTED_INTENTS:
            return intent

        # Fallback for slightly mismatched returns
        for supported in self.SUPPORTED_INTENTS:
            if supported in intent:
                return supported

        return "general_question"

```
