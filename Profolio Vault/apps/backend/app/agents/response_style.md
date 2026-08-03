# response_style.py

**Path:** `apps\backend\app\agents\response_style.py`

## Imports
- `app.schemas.enums`
- `app.schemas.research`

## Classes
- `ResponseStyleAgent`

## Functions
- `classify`
- `_determine_type`
- `_fact_query_style`
- `_product_query_style`
- `_comparison_query_style`
- `_procurement_query_style`
- `_fleet_planning_query_style`
- `_oem_strategy_query_style`
- `_market_research_query_style`
- `_portfolio_query_style`
- `_technical_deep_dive_style`
- `_general_qa_style`

## Source Code
```python
from app.schemas.enums import QueryType, ResponseStyleType
from app.schemas.research import ExtractedProduct, QueryPlan, ResponseStyle


class ResponseStyleAgent:
    """Classifies queries and assigns the appropriate dynamic response style."""

    def classify(self, plan: QueryPlan, products: list[ExtractedProduct]) -> ResponseStyle:
        style_type = self._determine_type(plan, products)

        # Build the style object based on type
        if style_type == ResponseStyleType.FACT_QUERY:
            return self._fact_query_style()
        elif style_type == ResponseStyleType.PRODUCT_QUERY:
            return self._product_query_style()
        elif style_type == ResponseStyleType.COMPARISON_QUERY:
            return self._comparison_query_style()
        elif style_type == ResponseStyleType.PROCUREMENT_QUERY:
            return self._procurement_query_style()
        elif style_type == ResponseStyleType.FLEET_PLANNING_QUERY:
            return self._fleet_planning_query_style()
        elif style_type == ResponseStyleType.OEM_STRATEGY_QUERY:
            return self._oem_strategy_query_style()
        elif style_type == ResponseStyleType.MARKET_RESEARCH_QUERY:
            return self._market_research_query_style()
        elif style_type == ResponseStyleType.PORTFOLIO_QUERY:
            return self._portfolio_query_style()
        elif style_type == ResponseStyleType.TECHNICAL_DEEP_DIVE:
            return self._technical_deep_dive_style()
        else:
            return self._general_qa_style()

    def _determine_type(
        self, plan: QueryPlan, products: list[ExtractedProduct]
    ) -> ResponseStyleType:
        q = plan.query.lower()
        query_type = plan.query_type
        facets = plan.intent_facets

        if "portfolio" in facets or "generate portfolio" in q or "all products" in q:
            return ResponseStyleType.PORTFOLIO_QUERY

        if query_type == QueryType.SPECIFICATION_QUERY or any(
            term in q for term in ("what is", "how much", "specs of", "specification")
        ):
            return ResponseStyleType.FACT_QUERY

        if query_type == QueryType.PRODUCT_COMPARISON or any(
            term in q for term in ("compare", "vs", "versus")
        ):
            return ResponseStyleType.COMPARISON_QUERY

        if any(term in q for term in ("recommend", "which truck", "should i buy", "procurement")):
            return ResponseStyleType.PROCUREMENT_QUERY

        if any(
            term in q
            for term in ("fleet", "100 trucks", "duty cycle", "deployment", "logistics company")
        ):
            return ResponseStyleType.FLEET_PLANNING_QUERY

        if query_type == QueryType.MANUFACTURER_QUERY and any(
            term in q for term in ("strategy", "analyze", "position")
        ):
            return ResponseStyleType.OEM_STRATEGY_QUERY

        if any(term in q for term in ("market", "leading oem", "industry", "segment")):
            return ResponseStyleType.MARKET_RESEARCH_QUERY

        if any(
            term in q for term in ("engine", "transmission", "technical", "architecture", "explain")
        ):
            return ResponseStyleType.TECHNICAL_DEEP_DIVE

        if query_type == QueryType.PRODUCT_DETAIL or any(
            term in q for term in ("tell me about", "overview")
        ):
            return ResponseStyleType.PRODUCT_QUERY

        return ResponseStyleType.GENERAL_QA

    def _fact_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.FACT_QUERY,
            sections=[],
            tone="informative",
            use_tables=False,
            use_narrative=True,
            avoid_sections=[
                "Executive Summary",
                "Competitive Benchmark",
                "Risk Analysis",
                "Decision Matrix",
            ],
            system_instruction=(
                "Answer naturally using pointwise bullet points or tabular format. Use short sentences. Avoid long paragraphs. "
                "Start directly with the answer. "
                "Include key specifications relevant to the question. "
                "End with: 'Conclusion: <one-sentence practical takeaway>' "
                "Do NOT add: Executive Summary, Competitive Benchmark, Risk Analysis, Decision Matrix."
            ),
        )

    def _product_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PRODUCT_QUERY,
            sections=[
                "Overview",
                "Key specifications",
                "Applications",
                "Advantages",
                "Operational suitability",
                "Conclusion",
            ],
            tone="informative",
            use_tables=False,
            use_narrative=True,
            avoid_sections=["Executive Summary", "Risk Analysis", "Decision Matrix"],
            system_instruction=(
                "Write as a knowledgeable product overview using pointwise bullet points or tabular format. Use short sentences. Avoid long paragraphs.\n"
                "1. Open with what this vehicle is and who it's for.\n"
                "2. Cover key specs clearly in points (not long paragraphs).\n"
                "3. Explain use cases and operational fit.\n"
                "4. Note any advantages or notable design features.\n"
                "5. End with: 'Conclusion: <practical recommendation>'\n"
                "Use bullet points or tabular format. Use short sentences. Avoid long paragraphs."
            ),
        )

    def _comparison_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.COMPARISON_QUERY,
            sections=[
                "Brief introduction",
                "Direct comparison",
                "Major differences",
                "Strengths of each",
                "Weaknesses of each",
                "Recommendation",
                "Conclusion",
            ],
            tone="analytical",
            use_tables=True,
            use_narrative=True,
            avoid_sections=["Executive Summary", "Risk Flags"],
            system_instruction=(
                "Structure:\n"
                "- Brief intro (2 sentences)\n"
                "- Direct comparison table (if 2 products)\n"
                "- Key differences explained in prose\n"
                "- Strengths of each option\n"
                "- Weaknesses of each option\n"
                "- Verdict: which for which use case\n"
                "- Conclusion: <final recommendation>\n"
                "Use markdown tables where useful."
            ),
        )

    def _procurement_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PROCUREMENT_QUERY,
            sections=[
                "Business analysis",
                "Operational considerations",
                "Cost considerations",
                "Tradeoffs",
                "Recommendation",
                "Conclusion",
            ],
            tone="consultant",
            use_tables=False,
            use_narrative=True,
            avoid_sections=["Executive Summary", "Competitive Benchmark"],
            system_instruction=(
                "Write as a senior fleet consultant recommendation:\n"
                "- Business context & requirement analysis\n"
                "- Vehicle options evaluated\n"
                "- Cost/operational tradeoffs\n"
                "- Clear recommendation with justification\n"
                "- Conclusion: <actionable decision guidance>\n"
                "Use pointwise format or tables. Keep sentences short and explanatory. Avoid long paragraphs."
            ),
        )

    def _fleet_planning_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.FLEET_PLANNING_QUERY,
            sections=[
                "Requirements analysis",
                "Vehicle options",
                "Pros and cons",
                "Procurement recommendation",
                "Fleet deployment considerations",
                "Conclusion",
            ],
            tone="consultant",
            use_tables=False,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                "Structure:\n"
                "- Requirements analysis\n"
                "- Recommended vehicle(s) with rationale\n"
                "- Operational deployment considerations\n"
                "- Fleet scalability factors\n"
                "- Conclusion: <deployment recommendation>\n"
                "Write in consultant advisory tone."
            ),
        )

    def _oem_strategy_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.OEM_STRATEGY_QUERY,
            sections=[
                "Company overview",
                "Product portfolio",
                "Market positioning",
                "Electrification strategy",
                "Target customers",
                "Competitive position",
                "Conclusion",
            ],
            tone="analytical",
            use_tables=False,
            use_narrative=True,
            avoid_sections=["Procurement Intelligence", "Risk Flags"],
            system_instruction=(
                "Structure:\n"
                "- Company overview (2-3 sentences)\n"
                "- Portfolio & product families\n"
                "- Market positioning\n"
                "- Electrification or technology strategy\n"
                "- Target customers\n"
                "- Competitive position\n"
                "- Conclusion: <strategic assessment>\n"
                "Write analytically. Use bullet lists for portfolio items."
            ),
        )

    def _market_research_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.MARKET_RESEARCH_QUERY,
            sections=[
                "Industry overview",
                "OEM comparison",
                "Market trends",
                "Future outlook",
                "Conclusion",
            ],
            tone="analytical",
            use_tables=True,
            use_narrative=True,
            avoid_sections=["Procurement Intelligence", "Risk Flags", "Decision Matrix"],
            system_instruction=(
                "Structure:\n"
                "- Industry overview\n"
                "- Key OEM comparison (table if multiple)\n"
                "- Market trends\n"
                "- Future outlook\n"
                "- Conclusion: <market assessment>\n"
                "Write as a market analyst."
            ),
        )

    def _portfolio_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PORTFOLIO_QUERY,
            sections=[
                "Portfolio Overview",
                "Categories",
                "Product Listings",
                "Specifications Table",
                "Sources",
            ],
            tone="informative",
            use_tables=True,
            use_narrative=False,
            avoid_sections=[],
            system_instruction=(
                "Generate structured output: categories, vehicle listing, specifications table, sources.\n"
                "This is the only style that uses the full structured report format."
            ),
        )

    def _technical_deep_dive_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.TECHNICAL_DEEP_DIVE,
            sections=[
                "Technical explanation",
                "Engineering details",
                "Performance implications",
                "Applications",
                "Conclusion",
            ],
            tone="technical",
            use_tables=False,
            use_narrative=True,
            avoid_sections=["Executive Summary", "Procurement Intelligence", "Decision Matrix"],
            system_instruction=(
                "Write as a technical expert:\n"
                "- Explain the technology/component clearly\n"
                "- Engineering specifications\n"
                "- Performance implications\n"
                "- Real-world application context\n"
                "- Conclusion: <engineering verdict>\n"
                "Use precise technical language. Avoid marketing language."
            ),
        )

    def _general_qa_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.GENERAL_QA,
            sections=[],
            tone="conversational",
            use_tables=False,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                "Answer naturally and clearly.\n"
                "Use proper pointwise or tabular format with short explanatory sentences. Avoid long paragraphs.\n"
                "End with a practical takeaway if relevant."
            ),
        )

```
