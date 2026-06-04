from app.schemas.enums import QueryType, VerificationStatus
from app.schemas.research import AgentReport, ExtractedProduct, QueryPlan, SourceRef, TrustData
from app.services.catalog import source_for


class ReportAgent:
    def generate(
        self,
        plan: QueryPlan,
        products: list[ExtractedProduct],
        trust: TrustData,
    ) -> AgentReport:
        products = self._rank_products(plan, products)
        sources = self._sources_for(products)

        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            return self._comparison(plan, products[:2], sources, trust)
        if plan.query_type == QueryType.PRODUCT_LIST:
            return self._list(plan, products, sources, trust)
        if plan.query_type == QueryType.SPECIFICATION_QUERY and products:
            return self._specs(plan, products[0], sources, trust)
        if products:
            return self._detail(plan, products[0], sources, trust)
        return self._empty(plan, trust)

    def _comparison(
        self,
        plan: QueryPlan,
        products: list[ExtractedProduct],
        sources: list[SourceRef],
        trust: TrustData,
    ) -> AgentReport:
        left, right = products
        labels = ["Powertrain", "Power", "Battery Capacity", "Range", "Charging", "GVW/GTW", "Use Cases"]
        specs = [
            {"label": label, "a": self._value(left, label), "b": self._value(right, label)}
            for label in labels
        ]
        return AgentReport(
            query=plan.query,
            executiveSummary=(
                f"{left.product_name} and {right.product_name} are compared using official OEM "
                "sources only. The validated facts show where each product has official evidence, "
                "and unsupported specifications are explicitly marked REJECT instead of guessed."
            ),
            keyFindings=[
                {"label": "Source Policy", "a": "Official OEM sources only"},
                {"label": "Best Fit", "a": f"{left.product_name}: {', '.join(left.use_cases[:2])}", "b": f"{right.product_name}: {', '.join(right.use_cases[:2])}"},
                {"label": "Validation", "a": f"{trust.evidenceCount} accepted evidence-backed facts"},
            ],
            specs=specs,
            comparisonHeaders=(left.product_name, right.product_name),
            advantages=[
                {"entity": left.product_name, "points": left.features[:3] or left.use_cases[:3]},
                {"entity": right.product_name, "points": right.features[:3] or right.use_cases[:3]},
            ],
            disadvantages=[
                {"entity": left.product_name, "points": self._missing_points(left)},
                {"entity": right.product_name, "points": self._missing_points(right)},
            ],
            recommendation=(
                f"Use {left.product_name} where its validated use cases match the duty cycle. "
                f"Use {right.product_name} where Scania's configurable battery, cab and charging "
                "options better fit the route profile. Validate final commercial configuration with the OEM."
            ),
            sources=sources,
            trust=trust,
        )

    def _list(
        self,
        plan: QueryPlan,
        products: list[ExtractedProduct],
        sources: list[SourceRef],
        trust: TrustData,
    ) -> AgentReport:
        specs = [
            {
                "label": product.product_name,
                "a": product.category,
                "b": self._value(product, "Use Cases"),
            }
            for product in products
        ]
        return AgentReport(
            query=plan.query,
            executiveSummary=(
                f"Found {len(products)} official-source-backed products matching the query. "
                "The MVP currently covers Volvo Trucks, Scania and Tata Motors Commercial Vehicles."
            ),
            keyFindings=[
                {"label": product.product_name, "a": product.powertrain if hasattr(product, "powertrain") else self._value(product, "Powertrain")}
                for product in products[:6]
            ],
            specs=specs,
            comparisonHeaders=("Product", "Validated Scope"),
            advantages=[
                {"entity": "Portfolio Coverage", "points": [f"{p.product_name}: {p.category}" for p in products[:4]]}
            ],
            disadvantages=[
                {"entity": "Known Gaps", "points": ["Some configuration-specific values remain REJECT unless verified in an official source."]}
            ],
            recommendation="Shortlist products by duty cycle, then request OEM configuration sheets for route-specific range, payload and charging assumptions.",
            sources=sources,
            trust=trust,
        )

    def _specs(
        self,
        plan: QueryPlan,
        product: ExtractedProduct,
        sources: list[SourceRef],
        trust: TrustData,
    ) -> AgentReport:
        specs = [
            {"label": label, "a": fact.value}
            for label, fact in product.attributes.items()
        ]
        return AgentReport(
            query=plan.query,
            executiveSummary=(
                f"Key specifications for {product.product_name} were extracted from official "
                "source material and validated for traceability. Fields marked REJECT are not "
                "currently source-backed in the available data."
            ),
            keyFindings=[{"label": item["label"], "a": item["a"]} for item in specs[:5]],
            specs=specs,
            advantages=[{"entity": product.product_name, "points": product.features[:3] or product.use_cases[:3]}],
            disadvantages=[{"entity": product.product_name, "points": self._missing_points(product)}],
            recommendation="Use these values as an official-source intelligence baseline and verify final order configuration with the OEM.",
            sources=sources,
            trust=trust,
        )

    def _detail(
        self,
        plan: QueryPlan,
        product: ExtractedProduct,
        sources: list[SourceRef],
        trust: TrustData,
    ) -> AgentReport:
        specs = [{"label": label, "a": fact.value} for label, fact in product.attributes.items()]
        return AgentReport(
            query=plan.query,
            executiveSummary=(
                f"{product.product_name} is a {product.category} from {product.manufacturer}. "
                f"The report uses official OEM source material and marks unsupported facts as REJECT."
            ),
            keyFindings=[
                {"label": "Manufacturer", "a": product.manufacturer},
                {"label": "Vehicle Type", "a": product.vehicle_type},
                {"label": "Powertrain", "a": self._value(product, "Powertrain")},
                {"label": "Primary Use", "a": ", ".join(product.use_cases[:3])},
            ],
            specs=specs,
            advantages=[{"entity": product.product_name, "points": product.features[:3] or product.use_cases[:3]}],
            disadvantages=[{"entity": product.product_name, "points": self._missing_points(product)}],
            recommendation="Treat this as a traceable product intelligence baseline and confirm route-specific commercial assumptions with the OEM.",
            sources=sources,
            trust=trust,
        )

    def _empty(self, plan: QueryPlan, trust: TrustData) -> AgentReport:
        return AgentReport(
            query=plan.query,
            executiveSummary="No official-source-backed products were found for this query in the MVP scope.",
            keyFindings=[{"label": "Scope", "a": "Volvo Trucks, Scania, Tata Motors Commercial Vehicles"}],
            specs=[],
            advantages=[],
            disadvantages=[],
            recommendation="Try one of the supported MVP queries or add the OEM to the registry.",
            sources=[],
            trust=trust,
        )

    def _rank_products(self, plan: QueryPlan, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        query = plan.query.lower()
        if "tata" in query and "volvo" in query:
            return sorted(products, key=lambda p: (not p.manufacturer.startswith("Tata"), p.product_name))
        if "volvo" in query and "scania" in query:
            preferred = {"Volvo FM Electric": 0, "Scania 45R Electric": 1, "Scania Battery Electric Truck": 2}
            return sorted(products, key=lambda p: preferred.get(p.product_name, 99))
        return products

    def _sources_for(self, products: list[ExtractedProduct]) -> list[SourceRef]:
        refs = {product.source_url: source_for(product.source_url) for product in products}
        for product in products:
            for fact in product.attributes.values():
                refs[fact.source] = source_for(fact.source)
        return list(refs.values())

    def _value(self, product: ExtractedProduct, label: str) -> str:
        fact = product.attributes.get(label)
        return fact.value if fact else "REJECT"

    def _missing_points(self, product: ExtractedProduct) -> list[str]:
        rejected = [label for label, fact in product.attributes.items() if fact.value == "REJECT"]
        if rejected:
            return [f"{label} needs an official configuration source" for label in rejected[:3]]
        return ["No major unsupported fields in the MVP evidence set"]
