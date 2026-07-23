from enum import Enum

class QueryCategory(Enum):
    SIMPLE = "Simple Question"
    PRODUCT_DETAILS = "Product Details"
    PORTFOLIO = "Portfolio Query"
    COMPARISON = "Product Comparison"
    COMPETITOR_ANALYSIS = "Competitor Analysis"
    MARKET_ANALYSIS = "Market Analysis"
    TECHNICAL = "Technical Explanation"
    RESEARCH = "Research Query"
    TREND = "Trend Analysis"
    RECOMMENDATION = "Recommendation"
    EXECUTIVE = "Executive Summary"
    REPORT = "Report Request"
    SPECIFICATION = "Specification Lookup"

class QueryClassifier:
    """
    Classifies the parsed query into one of the supported categories.
    Returns the category and a confidence score.
    """
    def classify(self, query: str, intent: dict) -> tuple[QueryCategory, float]:
        """
        Returns a tuple of (QueryCategory, confidence_score [0.0 - 1.0])
        """
        # Simple heuristic classification
        q_lower = query.lower()
        
        if intent.get("is_comparison"):
            return QueryCategory.COMPARISON, 0.95
            
        if intent.get("is_research") or "trend" in q_lower or "market" in q_lower:
            return QueryCategory.RESEARCH, 0.85
            
        if intent.get("is_portfolio"):
            return QueryCategory.PORTFOLIO, 0.90
            
        if intent.get("is_technical"):
            return QueryCategory.TECHNICAL, 0.90
            
        if "recommend" in q_lower or "suggest" in q_lower or "best" in q_lower:
            return QueryCategory.RECOMMENDATION, 0.88
            
        if "executive" in q_lower or "report" in q_lower:
            return QueryCategory.EXECUTIVE, 0.92
            
        if "spec" in q_lower or "detail" in q_lower:
            return QueryCategory.PRODUCT_DETAILS, 0.85

        # Default fallback
        return QueryCategory.SIMPLE, 0.70
