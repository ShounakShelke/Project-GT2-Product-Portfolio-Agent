from app.schemas.research import ExtractedProduct, QueryPlan, RawDocument
from app.services.catalog import PRODUCTS


class ExtractionAgent:
    async def extract(self, plan: QueryPlan, documents: list[RawDocument]) -> list[ExtractedProduct]:
        if "out_of_scope" in plan.filters:
            return []
        urls = {doc.source_url for doc in documents}
        query = plan.query.lower()
        products = []
        if plan.products:
            wanted = {name.lower() for name in plan.products}
            return [
                self._to_extracted(product)
                for product in PRODUCTS
                if product["product_name"].lower() in wanted
            ]
        for product in PRODUCTS:
            if product["source_url"] in urls or product["product_name"].lower() in query:
                products.append(self._to_extracted(product))
        if not products:
            products = [self._to_extracted(p) for p in PRODUCTS if self._matches_plan(p, plan)]
        return products

    def _matches_plan(self, product: dict, plan: QueryPlan) -> bool:
        if plan.manufacturers and product["manufacturer"] not in plan.manufacturers:
            return False
        if "electric" in plan.filters and "electric" not in product["powertrain"].lower():
            return False
        return True

    def _to_extracted(self, product: dict) -> ExtractedProduct:
        return ExtractedProduct(
            manufacturer=product["manufacturer"],
            product_name=product["product_name"],
            category=product["category"],
            vehicle_type=product["vehicle_type"],
            attributes=product["attributes"],
            use_cases=product["use_cases"],
            features=product["features"],
            source_url=product["source_url"],
            extraction_confidence=max((f.confidence for f in product["attributes"].values()), default=75),
        )
