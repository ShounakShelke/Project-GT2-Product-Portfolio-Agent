from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan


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

MANUFACTURER_ALIASES = {
    "volvo": "Volvo Trucks",
    "scania": "Scania",
    "tata": "Tata Motors Commercial Vehicles",
    "tata motors": "Tata Motors Commercial Vehicles",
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
    "trust",
}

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
        manufacturers = [canonical for alias, canonical in MANUFACTURER_ALIASES.items() if alias in q]
        manufacturers = list(dict.fromkeys(manufacturers))
        filters = []
        if "electric" in q or "ev" in q:
            filters.append("electric")
        if self._is_out_of_scope(q, products, manufacturers):
            filters.append("out_of_scope")

        if "compare" in q or " vs " in q or " versus " in q:
            query_type = QueryType.PRODUCT_COMPARISON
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
