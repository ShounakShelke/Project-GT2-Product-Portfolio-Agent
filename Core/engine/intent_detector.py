class IntentDetector:
    """
    Parses the user query to determine the primary intent.
    This represents the first stage of the response pipeline.
    """
    def __init__(self):
        # In a real implementation, this might call an LLM or use NLP to parse intent.
        pass

    def detect(self, query: str) -> dict:
        """
        Extracts intent vectors from the query.
        Returns a dictionary representing the parsed intent.
        """
        # Mock detection logic based on keywords
        q_lower = query.lower()
        intent = {
            "is_comparison": "vs" in q_lower or "compare" in q_lower,
            "is_portfolio": "portfolio" in q_lower or "offerings" in q_lower,
            "is_research": "research" in q_lower or "analysis" in q_lower or "trend" in q_lower,
            "is_technical": "how" in q_lower or "architecture" in q_lower or "code" in q_lower,
            "entities": self._extract_entities(q_lower)
        }
        return intent
        
    def _extract_entities(self, query: str) -> list:
        # Dummy entity extraction
        entities = []
        if "tata ace ev" in query:
            entities.append("Tata Ace EV")
        if "mahindra zeo" in query:
            entities.append("Mahindra Zeo")
        return entities
