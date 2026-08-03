# discovery.py

**Path:** `apps\backend\app\agents\discovery.py`

## Imports
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.catalog`
- `app.services.oem_registry`
- `app.services.registry_evidence`

## Classes
- `SourceDiscoveryService`

## Functions
- `discover`
- `_candidate_products`
- `coverage`
- `validate_url`

## Source Code
```python
from app.schemas.enums import SourceLevel
from app.schemas.research import DiscoveredSource, ExtractedProduct, OemCoverage, QueryPlan
from app.services.catalog import PRODUCTS, SOURCE_TEXT, source_for
from app.services.oem_registry import configured_oem_names
from app.services.registry_evidence import registry_evidence_sources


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
                source_level=SourceLevel.OFFICIAL,
                manufacturer=product["manufacturer"],
                product_hint=product["product_name"],
                title=source.title,
                seed_text=SOURCE_TEXT.get(source.url),
            )
        if plan.manufacturers:
            for source in registry_evidence_sources(plan.manufacturers):
                urls.setdefault(source.source_url, source)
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
            products = [
                p
                for p in PRODUCTS
                if p["manufacturer"].startswith("Tata") or p["manufacturer"] == "Volvo Trucks"
            ]
        elif "volvo" in query and "scania" in query:
            products = [
                p
                for p in PRODUCTS
                if p["product_name"]
                in {"Volvo FM Electric", "Scania 45R Electric", "Scania Battery Electric Truck"}
            ]

        if "electric" in plan.filters:
            products = [p for p in products if "electric" in p["powertrain"].lower()]
        return products

    def coverage(
        self,
        plan: QueryPlan,
        products: list[ExtractedProduct],
        sources: list[DiscoveredSource],
    ) -> list[OemCoverage]:
        requested = plan.requestedOems or plan.manufacturers
        if not requested:
            return []

        configured = {name.lower() for name in configured_oem_names()}
        sources_by_maker: dict[str, set[str]] = {}
        for source in sources:
            sources_by_maker.setdefault(source.manufacturer.lower(), set()).add(source.source_url)

        products_by_maker: dict[str, list[ExtractedProduct]] = {}
        for product in products:
            products_by_maker.setdefault(product.manufacturer.lower(), []).append(product)
            sources_by_maker.setdefault(product.manufacturer.lower(), set()).add(product.source_url)

        coverage: list[OemCoverage] = []
        for oem in dict.fromkeys(requested):
            key = oem.lower()
            maker_products = products_by_maker.get(key, [])
            is_configured = key in configured
            if maker_products:
                coverage.append(
                    OemCoverage(
                        oem=oem,
                        requested=True,
                        configured=is_configured,
                        evidenceStatus="Verified evidence available",
                        productsEvaluated=[product.product_name for product in maker_products],
                        sourcesFound=len(sources_by_maker.get(key, set())),
                        procurementUse="Can be evaluated",
                        notes="Verified seed evidence is available in the current DRAF knowledge base.",
                    )
                )
            elif is_configured:
                coverage.append(
                    OemCoverage(
                        oem=oem,
                        requested=True,
                        configured=True,
                        evidenceStatus="Configured OEM, but no verified product evidence ingested yet.",
                        productsEvaluated=[],
                        sourcesFound=0,
                        procurementUse="Cannot fairly evaluate yet",
                        notes="Run ingestion for official webpages, brochures, PDFs, or catalog sources before procurement scoring.",
                    )
                )
            else:
                coverage.append(
                    OemCoverage(
                        oem=oem,
                        requested=True,
                        configured=False,
                        evidenceStatus="Not configured in DRAF OEM registry",
                        productsEvaluated=[],
                        sourcesFound=0,
                        procurementUse="Outside configured scope",
                        notes="Add this OEM to the registry before ingestion and retrieval.",
                    )
                )
        return coverage

    def validate_url(self, url: str) -> bool:
        rejected = ("forum", "blog", "review", "news")
        return not any(part in url.lower() for part in rejected)

```
