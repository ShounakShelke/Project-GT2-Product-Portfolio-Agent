from app.schemas.enums import TrustLevel
from app.schemas.research import DiscoveredSource, QueryPlan
from app.services.catalog import PRODUCTS, SOURCE_TEXT, source_for


class SourceDiscoveryService:
    def discover(self, plan: QueryPlan) -> list[DiscoveredSource]:
        if "out_of_scope" in plan.filters:
            return []
        products = self._candidate_products(plan)
        urls: dict[str, DiscoveredSource] = {}
        for product in products:
            source = source_for(product["source_url"])
            urls[source.url] = DiscoveredSource(
                source_url=source.url,
                source_type=source.type,
                trust_level=TrustLevel.TRUSTED,
                manufacturer=product["manufacturer"],
                product_hint=product["product_name"],
                title=source.title,
                seed_text=SOURCE_TEXT.get(source.url),
            )
        return list(urls.values())

    def _candidate_products(self, plan: QueryPlan) -> list[dict]:
        query = plan.query.lower()
        products = PRODUCTS
        if plan.products:
            wanted = {p.lower() for p in plan.products}
            products = [p for p in products if p["product_name"].lower() in wanted]
        elif plan.manufacturers:
            wanted_makers = {m.lower() for m in plan.manufacturers}
            products = [p for p in products if p["manufacturer"].lower() in wanted_makers]
        elif "tata" in query and "volvo" in query:
            products = [p for p in PRODUCTS if p["manufacturer"].startswith("Tata") or p["manufacturer"] == "Volvo Trucks"]
        elif "volvo" in query and "scania" in query:
            products = [p for p in PRODUCTS if p["product_name"] in {"Volvo FM Electric", "Scania 45R Electric", "Scania Battery Electric Truck"}]

        if "electric" in plan.filters:
            products = [p for p in products if "electric" in p["powertrain"].lower()]
        return products or PRODUCTS

    def validate_url(self, url: str) -> bool:
        rejected = ("forum", "blog", "review", "news")
        return not any(part in url.lower() for part in rejected)
