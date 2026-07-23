# query_router.py

**Path:** `apps\backend\app\agents\query_router.py`

## Imports
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.oem_registry`
- `re`

## Classes
- `QueryRouter`

## Functions
- `classify`
- `_is_out_of_scope`
- `_is_recommendation_query`
- `_asks_all_configured_oems`
- `_research_intent_filters`
- `_intent_facets`
- `_required_sections`
- `_required_fields`

## Source Code
```python
from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan
from app.services.oem_registry import alias_map, all_oems


PRODUCT_ALIASES = {
    "volvo fm electric": "Volvo FM Electric",
    "scania 45r electric": "Scania 45R Electric",
    "scania 45r": "Scania 45R Electric",
    "tata signa 5530.s": "Tata Signa 5530.S",
    "signa 5530": "Tata Signa 5530.S",
    "prima e.55s": "Tata Prima E.55S",
    "tata ace ev": "Tata Ace EV",
    "ace ev": "Tata Ace EV",
}

COMMERCIAL_VEHICLE_TERMS = {
    "truck",
    "trucks",
    "commercial",
    "vehicle",
    "vehicles",
    "fleet",
    "logistics",
    "procurement",
    "oem",
    "portfolio",
    "spec",
    "specification",
    "technical",
    "battery",
    "electric",
    "ev",
    "range",
    "payload",
    "gvw",
    "gtw",
    "charging",
    "power",
    "torque",
    "tractor",
    "trailer",
    "distribution",
    "urban",
    "freight",
    "market",
    "strategy",
    "source",
}

RECOMMENDATION_TERMS = (
    "recommend",
    "recommendation",
    "best",
    "good",
    "procurement",
    "choosing between",
    "shortlist",
    "best oem",
    "fleet operator",
    "which platform",
)

OUT_OF_SCOPE_TERMS = {
    "nano",
    "car",
    "cars",
    "suv",
    "sedan",
    "hatchback",
    "passenger",
    "phone",
    "mobile",
    "laptop",
    "movie",
    "song",
    "cricket",
    "weather",
}


class QueryRouter:
    def classify(self, query: str) -> QueryPlan:
        q = query.lower()
        products = [canonical for alias, canonical in PRODUCT_ALIASES.items() if alias in q]
        manufacturer_hits = []
        for alias, canonical in alias_map().items():
            index = q.find(alias)
            if index >= 0:
                manufacturer_hits.append((index, -len(alias), canonical))
        manufacturers = []
        for _, _, canonical in sorted(manufacturer_hits):
            if canonical not in manufacturers:
                manufacturers.append(canonical)

        # [STEP 1: NLP COMPONENT & ENTITY EXTRACTION]
        # Dynamically isolate unknown commercial vehicle manufacturer
        if not manufacturers:
            import re

            # Light NER heuristic: look for Capitalized Words before keywords like "portfolio", "trucks", "ev", "commercial"
            # Or just take capitalized strings if they appear in a known pattern "Analyze [Brand] commercial..."
            match = re.search(
                r"(?:analyze|about|for|specs of|portfolio of)\s+([A-Z][a-zA-Z0-9-]*(?:\s+[A-Z][a-zA-Z0-9-]*)*)",
                query,
                re.IGNORECASE,
            )
            if match:
                extracted_brand = match.group(1).title()
                if extracted_brand.lower() not in {"all", "the", "commercial", "electric"}:
                    manufacturers.append(extracted_brand)
            else:
                # Fallback: find any sequence of capitalized words
                caps = re.findall(r"\b[A-Z][a-zA-Z0-9-]*\b", query)
                if caps:
                    # Exclude common non-brands
                    candidate = " ".join(
                        [c for c in caps if c.lower() not in {"analyze", "portfolio", "cv", "ev"}]
                    )
                    if candidate and len(candidate) > 2:
                        manufacturers.append(candidate)

        if self._asks_all_configured_oems(q):
            aliases = alias_map()
            manufacturers = [aliases.get(row["name"].lower(), row["name"]) for row in all_oems()]
            manufacturers = list(dict.fromkeys(manufacturers))
        requested_oems = manufacturers.copy()
        filters = []
        if "electric" in q or "ev" in q:
            filters.append("electric")
        if self._is_out_of_scope(q, products, manufacturers):
            filters.append("out_of_scope")
        elif manufacturers:
            filters.append("configured_oem")
        if self._is_recommendation_query(q):
            filters.append("procurement_recommendation")
        filters.extend(self._research_intent_filters(q))

        if "compare" in q or " vs " in q or " versus " in q:
            query_type = QueryType.PRODUCT_COMPARISON
        elif self._is_recommendation_query(q):
            query_type = QueryType.RESEARCH_QUERY
        elif any(
            term in q
            for term in (
                "spec",
                "specification",
                "technical",
                "battery capacity",
                "range",
                "payload",
                "gvw",
                "gtw",
                "charging",
                "power",
                "torque",
            )
        ):
            query_type = QueryType.SPECIFICATION_QUERY
        elif "show all" in q or "what products" in q or "offered by" in q or "range" in q:
            query_type = QueryType.PRODUCT_LIST
        elif (
            any(
                term in q
                for term in (
                    "tell me everything",
                    "complete product profile",
                    "product profile",
                    "profile",
                )
            )
            or products
        ):
            query_type = QueryType.PRODUCT_DETAIL
        elif manufacturers:
            query_type = QueryType.MANUFACTURER_QUERY
        else:
            query_type = QueryType.RESEARCH_QUERY

        intent_facets = self._intent_facets(q, query_type, manufacturers, products)
        required_sections = self._required_sections(intent_facets, query_type)
        required_fields = self._required_fields(intent_facets)
        decision_mode = (
            "procurement"
            if any(
                facet in intent_facets for facet in ("procurement", "fleet_planning", "comparison")
            )
            else "advisory"
        )
        execution_stages = [
            "query_classification",
            "research_planning",
            "source_discovery",
            "document_reading",
            "fact_extraction",
            "field_recovery",
            "validation",
            "conflict_resolution",
            "registry_persistence",
            "knowledge_graph_update",
            "retrieval_assembly",
            "competitive_analysis",
            "procurement_analysis",
            "decision_synthesis",
            "report_generation",
            "final_answer_generation",
        ]

        return QueryPlan(
            query=query,
            query_type=query_type,
            manufacturers=manufacturers,
            requestedOems=requested_oems,
            products=list(dict.fromkeys(products)),
            filters=filters,
            intent_facets=intent_facets,
            required_sections=required_sections,
            required_fields=required_fields,
            execution_stages=execution_stages,
            decision_mode=decision_mode,
        )

    def _is_out_of_scope(self, query: str, products: list[str], manufacturers: list[str]) -> bool:
        if products:
            return False
        has_maker = bool(manufacturers)
        has_cv_term = any(term in query for term in COMMERCIAL_VEHICLE_TERMS)
        has_out_term = any(term in query for term in OUT_OF_SCOPE_TERMS)
        if has_out_term and not has_cv_term:
            return True
        if has_maker:
            return False
        return not has_cv_term

    def _is_recommendation_query(self, query: str) -> bool:
        return any(term in query for term in RECOMMENDATION_TERMS)

    def _asks_all_configured_oems(self, query: str) -> bool:
        return any(
            term in query
            for term in (
                "all 34",
                "all oems",
                "all configured oems",
                "all companies",
                "every oem",
                "every company",
            )
        )

    def _research_intent_filters(self, query: str) -> list[str]:
        filters: list[str] = []
        if any(term in query for term in ("portfolio", "product range", "all products")):
            filters.append("portfolio_analysis")
        if any(
            term in query
            for term in ("fleet", "route", "duty cycle", "regional freight", "urban logistics")
        ):
            filters.append("fleet_planning")
        if any(
            term in query for term in ("procurement", "choosing between", "shortlist", "best oem")
        ):
            filters.append("procurement_analysis")
        if any(term in query for term in ("strategy", "positioning", "competitive")):
            filters.append("strategy_analysis")
        if any(term in query for term in ("market", "segment", "industry")):
            filters.append("market_analysis")
        return filters

    def _intent_facets(
        self,
        query: str,
        query_type: QueryType,
        manufacturers: list[str],
        products: list[str],
    ) -> list[str]:
        facets: list[str] = []
        if query_type == QueryType.PRODUCT_COMPARISON:
            facets.append("comparison")
        if products or query_type in {QueryType.PRODUCT_DETAIL, QueryType.SPECIFICATION_QUERY}:
            facets.append("product")
        if manufacturers or query_type == QueryType.MANUFACTURER_QUERY:
            facets.append("oem")
        if any(term in query for term in ("procurement", "recommend", "shortlist", "buy")):
            facets.append("procurement")
        if any(term in query for term in ("fleet", "route", "duty cycle", "deployment")):
            facets.append("fleet_planning")
        if any(term in query for term in ("market", "industry", "strategy", "positioning")):
            facets.append("market_intelligence")
        if any(term in query for term in ("portfolio", "all products", "product range")):
            facets.append("portfolio")
        return list(dict.fromkeys(facets))

    def _required_sections(self, intent_facets: list[str], query_type: QueryType) -> list[str]:
        sections = ["Answer", "Research Insights", "Sources"]
        if "comparison" in intent_facets:
            sections.extend(
                [
                    "Technical Analysis",
                    "Commercial Analysis",
                    "Operational Analysis",
                    "Competitive Benchmark",
                    "Procurement Recommendation",
                    "Risk Analysis",
                    "Final Decision",
                ]
            )
        if "oem" in intent_facets and query_type == QueryType.MANUFACTURER_QUERY:
            sections.extend(
                [
                    "Company Position",
                    "Portfolio Overview",
                    "Applications",
                    "Product Families",
                    "Market Strategy",
                    "Upcoming Models",
                    "Competitors",
                ]
            )
        if "fleet_planning" in intent_facets or "procurement" in intent_facets:
            sections.extend(
                [
                    "Recommended Vehicles",
                    "Operational Fit",
                    "Scalability",
                    "TCO Considerations",
                    "Risk Analysis",
                ]
            )
        return list(dict.fromkeys(sections))

    def _required_fields(self, intent_facets: list[str]) -> list[str]:
        fields = ["Powertrain", "Payload", "GVW", "Price", "Primary Application"]
        if "comparison" in intent_facets:
            fields.extend(["Competitors", "Advantages", "Disadvantages"])
        if "procurement" in intent_facets or "fleet_planning" in intent_facets:
            fields.extend(["Service Network", "Scalability", "Risk"])
        return list(dict.fromkeys(fields))

```
