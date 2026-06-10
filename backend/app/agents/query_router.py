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
        elif any(term in q for term in ("spec", "specification", "technical", "battery capacity", "range", "payload", "gvw", "gtw", "charging", "power", "torque")):
            query_type = QueryType.SPECIFICATION_QUERY
        elif "show all" in q or "what products" in q or "offered by" in q or "range" in q:
            query_type = QueryType.PRODUCT_LIST
        elif any(term in q for term in ("tell me everything", "complete product profile", "product profile", "profile")) or products:
            query_type = QueryType.PRODUCT_DETAIL
        elif manufacturers:
            query_type = QueryType.MANUFACTURER_QUERY
        else:
            query_type = QueryType.RESEARCH_QUERY

        return QueryPlan(
            query=query,
            query_type=query_type,
            manufacturers=manufacturers,
            requestedOems=requested_oems,
            products=list(dict.fromkeys(products)),
            filters=filters,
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
        if any(term in query for term in ("fleet", "route", "duty cycle", "regional freight", "urban logistics")):
            filters.append("fleet_planning")
        if any(term in query for term in ("procurement", "choosing between", "shortlist", "best oem")):
            filters.append("procurement_analysis")
        if any(term in query for term in ("strategy", "positioning", "competitive")):
            filters.append("strategy_analysis")
        if any(term in query for term in ("market", "segment", "industry")):
            filters.append("market_analysis")
        return filters
