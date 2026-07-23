# extraction.py

**Path:** `apps\backend\app\agents\extraction.py`

## Imports
- `app.schemas.research`
- `app.services.catalog`

## Classes
- `ExtractionAgent`

## Functions
- `_matches_plan`
- `_to_extracted`
- `_extract_from_documents`
- `_family_patterns`
- `_attributes_from_text`
- `_features_from_text`
- `_strategy_signal`
- `_range_phrase`
- `_fact`
- `_dedupe_products`

## Source Code
```python
from app.schemas.research import ExtractedProduct, FactValue, QueryPlan, RawDocument
from app.services.catalog import PRODUCTS


class ExtractionAgent:
    async def extract(
        self, plan: QueryPlan, documents: list[RawDocument]
    ) -> list[ExtractedProduct]:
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
        products.extend(self._extract_from_documents(plan, documents))
        return self._dedupe_products(products)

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
            extraction_evidence_weight=max(
                (f.evidence_weight for f in product["attributes"].values()), default=75
            ),
        )

    def _extract_from_documents(
        self, plan: QueryPlan, documents: list[RawDocument]
    ) -> list[ExtractedProduct]:
        extracted: list[ExtractedProduct] = []
        for doc in documents:
            maker = str(doc.metadata.get("manufacturer") or "")
            if plan.manufacturers and maker not in plan.manufacturers:
                continue
            text = " ".join(doc.raw_text.split())
            lowered = text.lower()
            for name, category, vehicle_type, terms, use_cases in self._family_patterns(maker):
                if any(term in lowered for term in terms):
                    extracted.append(
                        ExtractedProduct(
                            manufacturer=maker,
                            product_name=name,
                            category=category,
                            vehicle_type=vehicle_type,
                            attributes=self._attributes_from_text(
                                name, text, doc.source_url, use_cases
                            ),
                            use_cases=use_cases,
                            features=self._features_from_text(text),
                            source_url=doc.source_url,
                            extraction_evidence_weight=82,
                        )
                    )
        return self._dedupe_products(extracted)

    def _family_patterns(
        self, maker: str
    ) -> list[tuple[str, str, str, tuple[str, ...], list[str]]]:
        if maker == "ASHOK LEYLAND LIMITED":
            return [
                (
                    "Ashok Leyland Trucks",
                    "Truck portfolio",
                    "Medium and heavy commercial trucks",
                    ("trucks", "truck range", "gvw", "gtw"),
                    [
                        "Distribution",
                        "Long-haul transport",
                        "Construction",
                        "Tractor-trailer operations",
                    ],
                ),
                (
                    "Ashok Leyland Buses",
                    "Bus portfolio",
                    "Passenger buses",
                    ("buses", "bus", "9 to 80 seats"),
                    ["Public transport", "Staff transport", "School transport"],
                ),
                (
                    "Ashok Leyland Light Commercial Vehicles",
                    "LCV portfolio",
                    "Light commercial vehicles",
                    ("light commercial vehicles", "lcvs", "2t gvw"),
                    ["Last-mile delivery", "Urban logistics", "Regional distribution"],
                ),
                (
                    "Ashok Leyland Defense and Special Applications",
                    "Special applications",
                    "Defense and special application vehicles",
                    ("defense", "special applications"),
                    ["Defense mobility", "Special applications"],
                ),
                (
                    "Ashok Leyland Boss 1218 Electric",
                    "Electric truck",
                    "ICV electric truck",
                    ("boss 1218 electric",),
                    ["Urban freight", "Regional distribution"],
                ),
                (
                    "Ashok Leyland AVTR 55T Electric Tractor",
                    "Electric tractor",
                    "55T electric tractor",
                    ("avtr 55t electric tractor",),
                    ["Heavy freight", "Tractor-trailer operations"],
                ),
            ]
        if maker == "BHARATBENZ":
            return [
                (
                    "BharatBenz MDT",
                    "Truck portfolio",
                    "Medium duty trucks",
                    ("mdt", "10-19 tonnes", "medium duty"),
                    ["Regional logistics", "Cargo transport"],
                ),
                (
                    "BharatBenz HDT R",
                    "Truck portfolio",
                    "Heavy duty rigid trucks",
                    ("hdt r", "28-48 tonnes"),
                    ["Long-haul transport", "Rigid haulage"],
                ),
                (
                    "BharatBenz HDT RT",
                    "Truck portfolio",
                    "Heavy duty rigid tipper trucks",
                    ("hdt rt",),
                    ["Construction", "Tipper operations"],
                ),
                (
                    "BharatBenz HDT C",
                    "Truck portfolio",
                    "Heavy duty construction trucks",
                    ("hdt c", "19-35 tonnes"),
                    ["Construction", "Mining support"],
                ),
                (
                    "BharatBenz HDT T",
                    "Truck portfolio",
                    "Heavy duty tractors",
                    ("hdt t", "40-55 tonnes"),
                    ["Long-haul transport", "Tractor-trailer operations"],
                ),
                (
                    "BharatBenz Bus Chassis Family",
                    "Bus family",
                    "School, staff, medium duty and heavy duty bus chassis",
                    ("school bus", "staff bus", "bus chassis"),
                    ["School transport", "Staff transport", "Passenger mobility"],
                ),
            ]
        return [
            (
                f"{maker} Commercial Vehicle Portfolio",
                "OEM portfolio",
                "Commercial vehicle portfolio",
                ("truck", "bus", "vehicle", "commercial", "electric"),
                ["Commercial mobility"],
            )
        ]

    def _attributes_from_text(
        self, name: str, text: str, source_url: str, use_cases: list[str]
    ) -> dict[str, FactValue]:
        lowered = text.lower()
        powertrain = (
            "Battery electric"
            if "electric" in name.lower() or "electric" in lowered
            else "Commercial vehicle platform"
        )
        attrs = {
            "Powertrain": self._fact(powertrain, source_url, 82, text[:280]),
            "Use Cases": self._fact(", ".join(use_cases), source_url, 82, text[:280]),
            "Strategy Signal": self._fact(self._strategy_signal(text), source_url, 80, text[:280]),
        }
        gvw = self._range_phrase(text, ("gvw", "gtw", "tons", "tonnes", "seats"))
        if gvw:
            attrs["GVW/GTW"] = self._fact(gvw, source_url, 78, text[:280])
        return attrs

    def _features_from_text(self, text: str) -> list[str]:
        features = []
        lowered = text.lower()
        for term, label in (
            ("total cost of ownership", "Total cost of ownership focus"),
            ("reliability", "Reliability positioning"),
            ("safety", "Safety positioning"),
            ("electric", "Electric mobility signal"),
            ("local market", "Local operating-condition fit"),
        ):
            if term in lowered:
                features.append(label)
        return features or ["Official portfolio evidence discovered"]

    def _strategy_signal(self, text: str) -> str:
        lowered = text.lower()
        if "total cost of ownership" in lowered or "tco" in lowered:
            return "Portfolio positioned around operating economics and fleet productivity."
        if "wide range of applications" in lowered:
            return "Portfolio positioned around broad application coverage."
        if "tailored" in lowered:
            return "Portfolio positioned around market-specific operating conditions."
        return "Official source confirms commercial vehicle portfolio presence."

    def _range_phrase(self, text: str, keywords: tuple[str, ...]) -> str | None:
        sentences = [part.strip() for part in text.replace(";", ".").split(".") if part.strip()]
        for sentence in sentences:
            lowered = sentence.lower()
            if any(keyword in lowered for keyword in keywords) and any(
                char.isdigit() for char in sentence
            ):
                return sentence[:220]
        return None

    def _fact(self, value: str, source: str, evidence_weight: int, evidence: str) -> FactValue:
        return FactValue(
            value=value, source=source, evidence_weight=evidence_weight, evidence_text=evidence
        )

    def _dedupe_products(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        unique: dict[str, ExtractedProduct] = {}
        for product in products:
            unique.setdefault(product.product_name, product)
        return list(unique.values())

```
