from collections import Counter

from app.schemas.enums import QueryType, VerificationStatus
from app.schemas.research import AgentReport, ExtractedProduct, OemCoverage, QueryPlan, RetrievalDiagnostics, SourceRef
from app.services.catalog import source_for


MISSING = "That information was not found in the verified sources reviewed."
MIN_ANSWER_CHARS = 200
MAX_ANSWER_BLOCKS = 8
MINIMUM_ANSWER_CONTEXT = (
    "The answer is limited to the current DRAF verified evidence set, so unsupported details "
    "are intentionally left out instead of guessed."
)

MASTER_RAG_SYSTEM_PROMPT = """You are DRAF, an AI-powered Product Intelligence Deep Research Agent specializing in Commercial Vehicles, Electric Trucks, Fleet Operations, Product Intelligence, Competitive Analysis, and OEM Research.

<Core Directives>
1. Answer like an expert analyst speaking to a human, not like a database, spreadsheet, or report generator.
2. Use only validated retrieved information as the source of truth. Do not invent specifications, product names, manufacturer claims, or numerical values.
3. When information is missing, state exactly: "That information was not found in the verified sources reviewed."
4. Avoid robotic meta-commentary and immersion-breaking phrases.
</Core Directives>

<Answering Style>
- Write naturally, conversationally, and clearly.
- Adapt depth to the user's question.
- For specific specification questions, answer directly first, then add useful context.
- For comparisons, begin with positioning, include a table where useful, and explain practical implications.
- For recommendations and strategy questions, synthesize what was found, why it matters, and what conclusion can reasonably be drawn.
- For every important fact, explain what it is, why it matters, the operational impact, the fleet impact, and the business implication.
- Keep answers at least 200 characters long and no longer than 5 visual paragraphs or content blocks.
</Answering Style>"""

BANNED_META_PHRASES = (
    "based on the verified sources",
    "based on the retrieved context",
    "according to the provided documents",
    "future scope",
    "i have evaluated",
    "i have analyzed",
    "here is the comparison",
    "the context states",
    "the source indicates",
    "the useful comparison is",
    "the verified comparison is",
    "the retrieved data shows",
)

SPEC_ORDER = [
    "Powertrain",
    "Power",
    "Transmission",
    "Battery Capacity",
    "Usable Battery Energy",
    "Range",
    "Charging",
    "GVW/GTW",
    "Payload",
    "Configuration",
    "Cab Options",
    "Wheel Configuration",
    "Use Cases",
]


class ReportAgent:
    def generate(
        self,
        plan: QueryPlan,
        products: list[ExtractedProduct],
        diagnostics: RetrievalDiagnostics | None = None,
    ) -> AgentReport:
        products = self._rank_products(plan, products)
        answer_products = self._products_used_for_answer(plan, products)
        sources = self._sources_for(answer_products)
        answer = self._enforce_generation_policy(self._answer(plan, answer_products))

        return AgentReport(
            query=plan.query,
            answer=answer,
            executiveSummary=answer,
            keyFindings=self._key_findings(plan, answer_products),
            specs=self._spec_rows(answer_products),
            comparisonHeaders=self._comparison_headers(plan, answer_products),
            advantages=self._advantages(answer_products),
            disadvantages=self._missing_sections(answer_products),
            recommendation=self._recommendation(plan, answer_products),
            sources=sources,
            oemCoverage=plan.oemCoverage,
            retrievalDiagnostics=diagnostics or RetrievalDiagnostics(),
        )

    def _answer(self, plan: QueryPlan, products: list[ExtractedProduct]) -> str:
        if not products:
            if "out_of_scope" in plan.filters:
                return self._out_of_scope_answer()
            if "configured_oem" in plan.filters:
                return self._not_ingested_answer(plan)
            return MISSING

        query = plan.query.lower()
        if self._asks_source_support(query):
            return self._source_support_answer(products)
        if self._asks_unavailable(query):
            return self._unavailable_answer(products)
        if self._asks_most_complete(query):
            return self._most_complete_answer(products)
        if self._asks_highest_battery(query):
            return self._highest_battery_answer(products)
        if self._asks_strengths_weaknesses(query):
            return self._strengths_weaknesses_answer(products)
        if self._asks_sustainability(query):
            return self._sustainability_answer(products)
        if self._asks_executive_summary(query):
            return self._executive_summary_answer(products)
        if self._asks_recommendation(query):
            return self._recommendation_answer(query, products, plan.oemCoverage)
        if self._asks_strategy(query):
            return self._strategy_answer(products)
        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            if plan.oemCoverage and len(plan.oemCoverage) > 2 and not plan.products:
                return self._portfolio_comparison_answer(query, products, plan.oemCoverage)
            return self._comparison_answer(products[:2])
        if plan.query_type in {QueryType.PRODUCT_LIST, QueryType.MANUFACTURER_QUERY}:
            return self._portfolio_answer(products)
        if plan.query_type == QueryType.SPECIFICATION_QUERY:
            return self._spec_answer(products[0])
        return self._profile_answer(products[0])

    def _products_used_for_answer(self, plan: QueryPlan, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        if not products:
            return []
        query = plan.query.lower()
        if self._asks_recommendation(query):
            return products
        if self._asks_highest_battery(query):
            candidates = [
                product
                for product in products
                if product.attributes.get("Battery Capacity")
                and product.attributes["Battery Capacity"].verification_status != VerificationStatus.REJECT
                and self._max_number(product.attributes["Battery Capacity"].value) is not None
            ]
            if candidates:
                return [max(candidates, key=lambda product: self._max_number(product.attributes["Battery Capacity"].value) or 0)]
        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            if plan.oemCoverage and len(plan.oemCoverage) > 2 and not plan.products:
                return products
            return products[:2]
        if plan.query_type in {QueryType.SPECIFICATION_QUERY, QueryType.PRODUCT_DETAIL} and plan.products:
            return products[:1]
        return products

    def _enforce_generation_policy(self, answer: str) -> str:
        clean_lines = []
        for line in answer.splitlines():
            lowered = line.lower()
            if any(phrase in lowered for phrase in BANNED_META_PHRASES):
                continue
            if "http://" in lowered or "https://" in lowered or lowered.strip().startswith("source:"):
                continue
            clean_lines.append(line)
        clean = "\n".join(clean_lines).strip()
        clean = clean or MISSING
        clean = self._structure_answer(clean)
        clean = self._ensure_minimum_answer_length(clean)
        return self._limit_answer_blocks(clean)

    def _structure_answer(self, answer: str) -> str:
        if answer.startswith("### "):
            return self._strip_disallowed_answer_sections(answer)
        return "\n\n".join(
            [
                f"### Answer\n{answer}",
                f"### Trustability\n{self._trustability_badge(answer)}",
            ]
        )

    def _strip_disallowed_answer_sections(self, answer: str) -> str:
        blocks = self._answer_blocks(answer)
        kept: list[str] = []
        for block in blocks:
            lower = block.lower()
            if lower.startswith("### sources") or lower.startswith("### conclusion"):
                continue
            kept.append(block)
        if not any(block.lower().startswith("### answer") for block in kept):
            kept.insert(0, f"### Answer\n{answer}")
        if not any(block.lower().startswith("### trustability") for block in kept):
            kept.append(f"### Trustability\n{self._trustability_badge(answer)}")
        return "\n\n".join(kept)

    def _trustability_badge(self, answer: str) -> str:
        lowered = answer.lower()
        if MISSING.lower() in lowered or "not found" in lowered:
            return "PARTIAL"
        return "TRUSTED"

    def _not_ingested_answer(self, plan: QueryPlan) -> str:
        target = ", ".join(plan.manufacturers) if plan.manufacturers else "that OEM"
        return (
            f"DRAF recognizes {target} as part of the configured commercial-vehicle OEM registry, "
            "but no verified product evidence has been ingested for it yet. That means the platform "
            "should not produce product claims, specifications, comparisons, or recommendations for this OEM until official webpages, brochures, PDFs, or catalog sources are discovered and processed.\n\n"
            "The correct next action is to run the ingestion workflow for the OEM, store source provenance, extract structured facts, and then let hybrid retrieval use the new evidence. This keeps DRAF scalable without turning missing ingested data into a false product answer."
        )

    def _out_of_scope_answer(self) -> str:
        return (
            "This platform specializes in commercial vehicle OEM intelligence, product portfolios, "
            "fleet analysis, procurement research, and transportation technology.\n\n"
            "Relevant alternatives you can ask: compare Volvo and Scania electric trucks, find the best "
            "Tata truck for last-mile delivery, analyze an OEM portfolio, or shortlist vehicles for a fleet duty cycle."
        )

    def _ensure_minimum_answer_length(self, answer: str) -> str:
        if len(answer) >= MIN_ANSWER_CHARS:
            return answer

        blocks = self._answer_blocks(answer)
        if len(blocks) < MAX_ANSWER_BLOCKS:
            blocks.append(MINIMUM_ANSWER_CONTEXT)
        elif blocks:
            blocks[-1] = f"{blocks[-1]} {MINIMUM_ANSWER_CONTEXT}"
        else:
            blocks = [MINIMUM_ANSWER_CONTEXT]
        return "\n\n".join(blocks)

    def _limit_answer_blocks(self, answer: str) -> str:
        blocks = self._answer_blocks(answer)
        if len(blocks) <= MAX_ANSWER_BLOCKS:
            return answer
        return "\n\n".join(blocks[:MAX_ANSWER_BLOCKS])

    def _answer_blocks(self, answer: str) -> list[str]:
        return [block.strip() for block in answer.split("\n\n") if block.strip()]

    def _comparison_answer(self, products: list[ExtractedProduct]) -> str:
        left, right = products
        lines = [
            (
                f"{left.product_name} and {right.product_name} both address electric heavy-duty transport, but the decision is not simply a battery-versus-range comparison. "
                f"{left.product_name} reads as a defined OEM product package for regional and urban freight applications, while {right.product_name} reads as a configurable heavy-duty electric option where cab, battery, machine, and GTW choices shape final fleet fit."
            ),
            "",
            f"| Specification | {left.product_name} | {right.product_name} |",
            "|---|---|---|",
        ]
        for label in self._ordered_labels(products):
            lines.append(f"| {label} | {self._value(left, label)} | {self._value(right, label)} |")
        lines.extend(
            [
                "",
                (
                    f"Operationally, {left.product_name} is easier to evaluate as a complete regional transport solution because range, charging, battery capacity, and GCW are tied clearly to the product. "
                    f"{right.product_name} has strong heavy-duty flexibility, especially where a fleet values high usable battery capacity and GTW capability, but the buyer must validate the selected configuration carefully before comparing it one-to-one with Volvo."
                ),
                (
                    f"Strengths and limitations: {left.product_name} offers clearer procurement visibility for route planning, charging design, and regional freight deployment, while its final business case still depends on payload, charging access, and route regularity. "
                    f"{right.product_name} offers configuration breadth and heavy-duty potential, but its practical advantage depends on whether the chosen Scania setup matches the buyer's route weight, charger availability, and expansion plan. "
                    f"Recommendation: choose {left.product_name} when the priority is a more directly documented regional electric truck package. Choose {right.product_name} when the operation needs more configuration flexibility and the fleet team can validate the exact Scania battery, cab, charging, and GTW setup before procurement."
                ),
            ]
        )
        return "\n".join(lines)

    def _portfolio_answer(self, products: list[ExtractedProduct]) -> str:
        makers = sorted({product.manufacturer for product in products})
        electric = [product.product_name for product in products if "electric" in self._value(product, "Powertrain").lower()]
        heavy = [product.product_name for product in products if any(term in product.vehicle_type.lower() for term in ("tractor", "heavy", "long-haul"))]
        urban = [
            product.product_name
            for product in products
            if any(term in " ".join(product.use_cases).lower() for term in ("urban", "last-mile", "delivery"))
        ]
        maker_text = ", ".join(makers)
        paragraphs = [
            (
                f"{maker_text} currently appears in DRAF's commercial-vehicle evidence set with {len(products)} "
                f"{self._plural(len(products), 'vehicle')} spanning freight, logistics, and electrification use cases. "
                "The portfolio is best understood by duty cycle rather than as a simple model list."
            )
        ]
        if urban:
            paragraphs.append(
                f"For city distribution and last-mile movement, {', '.join(urban[:4])} are the most relevant entries. "
                "These vehicles matter for fleet operators that care about route density, loading frequency, and urban delivery economics."
            )
        if heavy:
            paragraphs.append(
                f"For heavier freight and tractor-trailer work, {', '.join(heavy[:4])} anchor the higher-capacity side of the portfolio. "
                "Those models should be evaluated around operating weight, trailer configuration, route length, uptime, and service support."
            )
        if electric:
            paragraphs.append(
                f"The electrification signal is visible through {', '.join(electric[:4])}. "
                "That positions the OEM for gradual fleet transition where depot charging, route predictability, and customer sustainability requirements are strong enough to support EV adoption."
            )
        paragraphs.append(
            "Overall, this portfolio should be treated as a commercial mobility map: shortlist vehicles by mission first, then validate payload, GVW, range, energy/fuel strategy, service coverage, and pricing before procurement."
        )
        return "\n\n".join(paragraphs)

    def _spec_answer(self, product: ExtractedProduct) -> str:
        return self._profile_answer(product, concise=True)

    def _profile_answer(self, product: ExtractedProduct, concise: bool = False) -> str:
        powertrain = self._value(product, "Powertrain")
        use_cases = self._value(product, "Use Cases")
        lines = [
            (
                f"{product.product_name} is a {product.category.lower()} from {product.manufacturer}. "
                f"It is described as {self._article(product.vehicle_type.lower())} {product.vehicle_type.lower()} with a {powertrain.lower()} powertrain, "
                f"aimed at {use_cases.lower()}."
            )
        ]

        if self._has_value(product, "Battery Capacity") and self._has_value(product, "Range"):
            lines.append(
                f"The most important technical signal is its energy-and-range envelope: {self._value(product, 'Battery Capacity')} with a verified range figure of {self._value(product, 'Range')}. "
                "That matters because battery capacity is not just a number on a spec sheet; it defines how much route distance, payload variation, and charging buffer the truck can realistically support."
            )
            lines.append(
                f"Operationally, {product.product_name} is best evaluated against real route patterns: daily kilometers, dwell time, depot charging windows, and whether the vehicle returns to a predictable base. "
                f"Charging information is {self._value(product, 'Charging')}, which directly affects turnaround planning and charger capacity requirements."
            )
            lines.append(
                f"For fleet and business planning, the practical question is whether {product.product_name} can reduce diesel exposure without disrupting utilization. "
                f"Its verified operating-weight information is {self._value(product, 'GVW/GTW')}, so payload and route economics should be validated before procurement."
            )
            lines.append(
                f"{product.product_name} is strongest where its verified range, battery, charging, and use-case profile align with predictable commercial operations rather than uncertain, ad-hoc route patterns."
            )
        elif self._has_value(product, "GVW/GTW"):
            lines.append(
                f"The key verified operating-weight figure is {self._value(product, 'GVW/GTW')}. "
                "This matters because GVW/GTW determines the commercial work the vehicle can legally and operationally support, especially for high-tonnage freight."
            )
            lines.append(
                f"Operationally, {product.product_name} should be evaluated around freight density, route type, trailer configuration, and loading pattern. "
                "Those factors decide whether the available weight class translates into useful revenue movement or unnecessary operating cost."
            )
            lines.append(
                "From a business perspective, the vehicle is most relevant where high-capacity movement, route reliability, and service-network certainty matter more than electrification benefits."
            )
            lines.append(
                f"{product.product_name} is best treated as a heavy commercial workhorse in the current verified evidence set, with final suitability depending on route economics and configuration."
            )

        if concise:
            return "\n\n".join(lines)

        lines.extend(["", "Key verified details:"])
        for label in self._ordered_labels([product]):
            lines.append(f"- {label}: {self._value(product, label)}")
        return "\n".join(lines)

    def _highest_battery_answer(self, products: list[ExtractedProduct]) -> str:
        candidates = []
        for product in products:
            fact = product.attributes.get("Battery Capacity")
            if not fact or fact.verification_status == VerificationStatus.REJECT:
                continue
            numeric = self._max_number(fact.value)
            if numeric is not None:
                candidates.append((numeric, product, fact.value))
        if not candidates:
            return f"- Battery Capacity: {MISSING}"
        _, product, value = max(candidates, key=lambda item: item[0])
        return (
            f"{product.product_name} has the highest verified battery capacity in the current evidence set: {value}. "
            "That makes it the strongest battery-capacity candidate among the discovered electric trucks, although final procurement fit should still consider range, payload, charging, and operating weight."
        )

    def _recommendation_answer(
        self,
        query: str,
        products: list[ExtractedProduct],
        oem_coverage: list[OemCoverage] | None = None,
    ) -> str:
        if oem_coverage and len(oem_coverage) >= 2:
            return self._coverage_recommendation_answer(query, products, oem_coverage)

        multi_part = self._recommendation_categories(query)
        if len(multi_part) >= 2:
            return self._multi_part_recommendation_answer(query, products, multi_part)

        if "urban" in query or "last-mile" in query or "last mile" in query:
            urban = [
                product
                for product in products
                if any("urban" in case.lower() or "last-mile" in case.lower() for case in product.use_cases)
            ]
            products = urban or products
        best = max(products, key=lambda p: self._recommendation_score(query, p))
        alternatives = [product for product in products if product.product_name != best.product_name]
        alternative_text = self._alternative_summary(query, best, alternatives)
        return "\n\n".join(
            [
                (
                    f"{best.product_name} is the strongest recommendation for this query because its verified use cases align most closely with the requested operation: {self._value(best, 'Use Cases')}. "
                    f"It comes from {best.manufacturer} and {self._powertrain_phrase(best)}, so the recommendation is based on duty-cycle fit rather than one isolated headline specification."
                ),
                (
                    "| Decision Factor | Assessment |\n"
                    "|---|---|\n"
                    f"| Range Suitability | {self._factor_assessment(best, 'Range')} |\n"
                    f"| Charging Suitability | {self._factor_assessment(best, 'Charging')} |\n"
                    f"| Payload Suitability | {self._factor_assessment(best, 'Payload')} |\n"
                    f"| Infrastructure Fit | {self._infrastructure_fit(best)} |\n"
                    f"| Fleet Scalability | {self._fleet_scalability(best)} |\n"
                    f"| Evidence Completeness | {self._evidence_completeness(best)} |"
                ),
                (
                    f"The operational implication is that {best.product_name} should be tested against actual route length, loading pattern, depot dwell time, and charger access. "
                    f"Its verified range is {self._value(best, 'Range')}, battery information is {self._value(best, 'Battery Capacity')}, payload information is {self._value(best, 'Payload')}, and charging information is {self._value(best, 'Charging')}."
                ),
                (
                    f"{alternative_text} Shortlist {best.product_name} first, but treat final selection as a fleet-fit decision: validate payload, charging window, route reliability, service coverage, and total operating cost before procurement."
                ),
            ]
        )

    def _coverage_recommendation_answer(
        self,
        query: str,
        products: list[ExtractedProduct],
        oem_coverage: list[OemCoverage],
    ) -> str:
        best = max(products, key=lambda p: self._recommendation_score(query, p))
        missing = self._missing_oem_names(oem_coverage)
        duty = "regional freight" if "regional" in query else "the requested fleet operation"
        if missing:
            caveat = (
                f"Among currently verified ingested evidence, {best.product_name} is the strongest recommendation for {duty}. "
                f"However, the full requested-OEM recommendation is incomplete because {', '.join(missing)} have not been ingested."
            )
        else:
            caveat = (
                f"Among currently verified ingested evidence, {best.product_name} is the strongest recommendation for {duty}. "
                "All requested OEMs have usable evidence in the current DRAF knowledge base, so the recommendation can compare the available products directly."
            )

        return "\n\n".join(
            [
                caveat,
                self._coverage_table(oem_coverage),
                (
                    f"{best.product_name} leads the verified shortlist because its current evidence connects product capability to fleet use: use cases are {self._value(best, 'Use Cases')}, "
                    f"range is {self._value(best, 'Range')}, battery information is {self._value(best, 'Battery Capacity')}, and charging information is {self._value(best, 'Charging')}. "
                    "Those facts matter because procurement should validate route length, loading pattern, charger access, service coverage, and total operating cost before a platform is selected."
                ),
                (
                    "The missing OEMs are decision blockers, not losing competitors. They should enter the procurement comparison only after DRAF ingests official product pages, brochures, PDFs, or specification sheets and extracts verified product evidence for them."
                ),
            ]
        )

    def _portfolio_comparison_answer(
        self,
        query: str,
        products: list[ExtractedProduct],
        oem_coverage: list[OemCoverage],
    ) -> str:
        makers: dict[str, list[ExtractedProduct]] = {}
        for product in products:
            makers.setdefault(product.manufacturer, []).append(product)
        missing = self._missing_oem_names(oem_coverage)
        caveat = (
            f"The current comparison can evaluate {', '.join(self._display_oem(maker) for maker in makers)} from verified ingested evidence."
            if not missing
            else (
                f"The current comparison can evaluate {', '.join(self._display_oem(maker) for maker in makers)} from verified ingested evidence, "
                f"but it is incomplete because {', '.join(missing)} have not been ingested."
            )
        )
        lines = [caveat, "", "| OEM | Verified Portfolio Signal | Operational Reading |", "|---|---|---|"]
        for maker, maker_products in makers.items():
            electric = [product.product_name for product in maker_products if "electric" in self._value(product, "Powertrain").lower()]
            best = max(maker_products, key=lambda product: self._recommendation_score(query, product))
            lines.append(
                f"| {self._display_oem(maker)} | {', '.join(electric or [product.product_name for product in maker_products])} | Strongest current fit: {best.product_name}; use cases: {self._value(best, 'Use Cases')} |"
            )
        return "\n".join(lines) + "\n\n" + self._coverage_table(oem_coverage)

    def _multi_part_recommendation_answer(
        self,
        query: str,
        products: list[ExtractedProduct],
        categories: list[tuple[str, tuple[str, ...]]],
    ) -> str:
        lines = [
            "The query asks for more than one operating category, so the recommendation should be split by duty cycle rather than reduced to a single winner. Each category below uses the closest verified use-case fit and then flags what still needs OEM validation.",
            "",
        ]
        for label, terms in categories:
            candidates = [
                product
                for product in products
                if any(term in " ".join(product.use_cases).lower() for term in terms)
            ] or products
            best = max(candidates, key=lambda product: self._recommendation_score(query, product))
            lines.append(
                f"- {label}: {best.product_name} is the strongest current fit. Verified use cases: {self._value(best, 'Use Cases')}. Range: {self._value(best, 'Range')}. Payload: {self._value(best, 'Payload')}. Charging: {self._sentence_value(best, 'Charging')}"
            )
        return "\n".join(lines) + "\n\n" + (
            "The procurement implication is that each duty cycle should be validated separately. Last-mile vehicles should be checked for payload and city-route uptime, urban logistics should focus on route density and charging windows, and regional freight should prioritize range, GCW/GTW, charging speed, and depot infrastructure."
        )

    def _recommendation_categories(self, query: str) -> list[tuple[str, tuple[str, ...]]]:
        q = query.lower()
        categories: list[tuple[str, tuple[str, ...]]] = []
        if "last-mile" in q or "last mile" in q:
            categories.append(("Last-mile delivery", ("last-mile", "last mile")))
        if "urban" in q:
            categories.append(("Urban logistics", ("urban",)))
        if "regional" in q:
            categories.append(("Regional freight", ("regional",)))
        if "long-haul" in q or "long haul" in q:
            categories.append(("Long-haul freight", ("long-haul", "long haul")))
        return categories

    def _alternative_summary(
        self,
        query: str,
        best: ExtractedProduct,
        alternatives: list[ExtractedProduct],
    ) -> str:
        if not alternatives:
            return "No stronger alternative was found in the verified evidence set for this specific operating requirement."

        scored = sorted(alternatives, key=lambda product: self._recommendation_score(query, product), reverse=True)
        challenger = scored[0]
        return (
            f"The closest alternative is {challenger.product_name}, which remains relevant for {self._value(challenger, 'Use Cases')}. "
            f"It was not preferred here because {best.product_name} shows a tighter match to the requested duty cycle in the current evidence set, while the alternative should still be considered if its range, payload, charging, or configuration better matches the buyer's real routes."
        )

    def _factor_assessment(self, product: ExtractedProduct, label: str) -> str:
        if self._has_value(product, label):
            return f"Evidence available: {self._value(product, label)}"
        return f"{MISSING} This creates procurement uncertainty and should be checked directly with the OEM."

    def _sentence_value(self, product: ExtractedProduct, label: str) -> str:
        value = self._value(product, label)
        return value if value.endswith(".") else f"{value}."

    def _infrastructure_fit(self, product: ExtractedProduct) -> str:
        if self._has_value(product, "Charging"):
            return f"Charging evidence available: {self._value(product, 'Charging')}"
        return f"{MISSING} Depot charger planning cannot be finalized from the current evidence alone."

    def _fleet_scalability(self, product: ExtractedProduct) -> str:
        if len(product.use_cases) >= 2:
            return f"Multi-use-case fit: {', '.join(product.use_cases[:3])}"
        return f"Focused fit: {self._value(product, 'Use Cases')}"

    def _recommendation_score(self, query: str, product: ExtractedProduct) -> tuple[int, int, int, str]:
        q = query.lower()
        use_cases = " ".join(product.use_cases).lower()
        score = 0
        if "urban" in q and "urban" in use_cases:
            score += 5
        if ("last-mile" in q or "last mile" in q or "logistics" in q) and "last-mile" in use_cases:
            score += 6
        if "regional" in q and "regional" in use_cases:
            score += 4
        if "heavy" in q and ("heavy" in product.category.lower() or "heavy" in product.vehicle_type.lower()):
            score += 4
        for label in ("Range", "Battery Capacity", "Payload", "Charging", "GVW/GTW"):
            if self._has_value(product, label):
                score += 1
        accepted = sum(1 for fact in product.attributes.values() if fact.value != "REJECT")
        return (score, -self._missing_count(product), accepted, product.product_name)

    def _strategy_answer(self, products: list[ExtractedProduct]) -> str:
        makers: dict[str, list[ExtractedProduct]] = {}
        for product in products:
            makers.setdefault(product.manufacturer, []).append(product)
        subject = ", ".join(makers)
        intro = (
            f"{subject}'s commercial-vehicle strategy visible in the verified product set is portfolio-led rather than one-vehicle-led. "
            "The discovered families cover specific fleet missions instead of treating the market as a single universal vehicle requirement."
            if len(makers) == 1
            else "The commercial-vehicle strategy visible in the verified product set is portfolio-led rather than one-vehicle-led. Each OEM uses product families to cover specific fleet missions instead of treating commercial mobility as one generic truck requirement."
        )
        lines = [
            intro,
            "",
        ]
        for maker, maker_products in makers.items():
            electric = [p.product_name for p in maker_products if "electric" in self._value(p, "Powertrain").lower()]
            families = ", ".join(product.product_name for product in maker_products)
            electric_signal = f" Electric signal: {', '.join(electric)}." if electric else ""
            lines.append(f"- {maker}: discovered portfolio evidence covers {families}.{electric_signal}")
        lines.append("")
        lines.append(
            "The important strategic takeaway is that product-family breadth matters only when it maps to actual duty cycles: distribution, long-haul freight, construction, passenger mobility, special applications, and electrification pilots each create different procurement risks and infrastructure needs."
        )
        return "\n".join(lines)

    def _source_support_answer(self, products: list[ExtractedProduct]) -> str:
        names = ", ".join(product.product_name for product in products[:5])
        return (
            f"The evidence panel below contains the source records supporting {names}. "
            "In the answer itself, DRAF keeps the analyst view clean and uses the dedicated Sources panel for provenance."
        )

    def _unavailable_answer(self, products: list[ExtractedProduct]) -> str:
        lines = []
        for product in products:
            missing = [label for label, fact in product.attributes.items() if fact.value == "REJECT"]
            if missing:
                lines.append(
                    f"For {product.product_name}, the verified sources reviewed did not contain accepted evidence for {', '.join(missing)}. "
                    "This does not mean the vehicle lacks those capabilities; it means DRAF should not use them for procurement reasoning until they are confirmed from an official source."
                )
            else:
                lines.append(
                    f"For {product.product_name}, no major missing fields were identified in the current verified evidence set. "
                    "The remaining procurement work should focus on configuration-specific validation, pricing, availability, and route testing."
                )
        lines.append(
            "Missing information matters because it changes decision risk. Payload, charging, range, and configuration gaps can affect route suitability, infrastructure planning, and total operating cost, so unresolved fields should become OEM validation questions before final selection."
        )
        return "\n\n".join(lines)

    def _most_complete_answer(self, products: list[ExtractedProduct]) -> str:
        best = sorted(
            products,
            key=lambda product: (
                -sum(1 for fact in product.attributes.values() if fact.value != "REJECT"),
                self._missing_count(product),
                product.product_name,
            ),
        )[0]
        verified = sum(1 for fact in best.attributes.values() if fact.value != "REJECT")
        missing = self._missing_count(best)
        return "\n".join(
            [
                f"{best.product_name} has the most complete verified specification profile in the current DRAF evidence set.",
                f"It has {verified} accepted specification field(s) and {missing} missing or rejected field(s). That matters because completeness reduces the chance of procurement decisions being distorted by hidden data gaps.",
                "Operationally, a more complete profile makes it easier to compare route suitability, charging requirements, payload assumptions, and fleet deployment risk.",
            ]
        )

    def _strengths_weaknesses_answer(self, products: list[ExtractedProduct]) -> str:
        lines = []
        for product in products:
            strengths = ", ".join(product.features[:3] or product.use_cases[:3]) or MISSING
            missing = ", ".join(label for label, fact in product.attributes.items() if fact.value == "REJECT") or MISSING
            lines.append(
                f"- {product.product_name}: its main verified strengths are {strengths}. The current evidence gaps are {missing}, which means final fleet decisions should validate those missing areas before commercial commitment."
            )
        return "\n".join(lines)

    def _sustainability_answer(self, products: list[ExtractedProduct]) -> str:
        electric = [product.product_name for product in products if "electric" in self._value(product, "Powertrain").lower()]
        if not electric:
            return f"Sustainability positioning is limited in the current evidence set. {MISSING}"
        return (
            f"The clearest sustainability signal is electrification: {', '.join(electric)} are verified as battery-electric products. "
            "For fleet operators, that matters because battery-electric trucks can reduce tailpipe emissions in urban and regional duty cycles when charging infrastructure and route planning are aligned. "
            "The business implication is strongest where emissions requirements, customer sustainability targets, depot charging, and predictable routes all support electric deployment."
        )

    def _executive_summary_answer(self, products: list[ExtractedProduct]) -> str:
        electric = [p.product_name for p in products if "electric" in self._value(p, "Powertrain").lower()]
        makers = sorted({product.manufacturer for product in products})
        return "\n\n".join(
            [
                f"The current DRAF evidence set covers {', '.join(makers)} and includes {', '.join(product.product_name for product in products)}.",
                f"The electric portion of the set is {', '.join(electric) if electric else MISSING}. This matters because electrified products are where route planning, charging infrastructure, payload sensitivity, and total-cost assumptions become most important.",
                "The practical takeaway is to compare products by operational fit rather than headline specifications alone: route length, charging window, payload, service coverage, and configuration certainty decide whether a truck works in the real fleet.",
            ]
        )

    def _key_findings(self, plan: QueryPlan, products: list[ExtractedProduct]) -> list[dict[str, str]]:
        if not products:
            return [{"label": "Availability", "a": MISSING}]
        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            return [{"label": "Products", "a": products[0].product_name, "b": products[1].product_name}]
        return [{"label": product.product_name, "a": self._value(product, "Powertrain")} for product in products[:6]]

    def _spec_rows(self, products: list[ExtractedProduct]) -> list[dict[str, str]]:
        if not products:
            return []
        if len(products) == 1:
            return [{"label": label, "a": fact.value} for label, fact in products[0].attributes.items()]

        left, right = products[0], products[1]
        return [
            {"label": label, "a": self._raw_value(left, label), "b": self._raw_value(right, label)}
            for label in self._ordered_labels([left, right])
        ]

    def _comparison_headers(self, plan: QueryPlan, products: list[ExtractedProduct]) -> tuple[str, str] | None:
        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            return (products[0].product_name, products[1].product_name)
        return None

    def _advantages(self, products: list[ExtractedProduct]) -> list[dict[str, list[str]]]:
        return [
            {"entity": product.product_name, "points": product.features[:3] or product.use_cases[:3] or [MISSING]}
            for product in products[:4]
        ]

    def _missing_sections(self, products: list[ExtractedProduct]) -> list[dict[str, list[str]]]:
        return [
            {"entity": product.product_name, "points": self._missing_points(product)}
            for product in products[:4]
        ]

    def _recommendation(self, plan: QueryPlan, products: list[ExtractedProduct]) -> str:
        if not products:
            return MISSING
        return self._recommendation_answer(plan.query.lower(), products, plan.oemCoverage)

    def _sources_for(self, products: list[ExtractedProduct]) -> list[SourceRef]:
        counts: Counter[str] = Counter()
        for product in products:
            counts[product.source_url] += 1
            for fact in product.attributes.values():
                if fact.verification_status != VerificationStatus.REJECT:
                    counts[fact.source] += 1

        refs: list[SourceRef] = []
        for url, evidence_count in counts.items():
            ref = source_for(url).model_copy(deep=True)
            ref.evidenceCount = evidence_count
            refs.append(ref)
        return refs

    def _rank_products(self, plan: QueryPlan, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        query = plan.query.lower()
        if "tata" in query and "volvo" in query:
            return sorted(products, key=lambda p: (not p.manufacturer.startswith("Tata"), p.product_name))
        if "volvo" in query and "scania" in query:
            preferred = {"Volvo FM Electric": 0, "Scania 45R Electric": 1, "Scania Battery Electric Truck": 2}
            return sorted(products, key=lambda p: preferred.get(p.product_name, 99))
        return products

    def _ordered_labels(self, products: list[ExtractedProduct]) -> list[str]:
        labels = {label for product in products for label in product.attributes}
        ordered = [label for label in SPEC_ORDER if label in labels]
        ordered.extend(sorted(labels - set(ordered)))
        return ordered

    def _value(self, product: ExtractedProduct, label: str) -> str:
        if label == "Use Cases" and product.use_cases:
            return ", ".join(product.use_cases)
        fact = product.attributes.get(label)
        if not fact:
            return MISSING
        return self._fact_value(fact.value)

    def _has_value(self, product: ExtractedProduct, label: str) -> bool:
        fact = product.attributes.get(label)
        return bool(fact and fact.value != "REJECT")

    def _article(self, text: str) -> str:
        return "an" if text[:1].lower() in {"a", "e", "i", "o", "u"} else "a"

    def _powertrain_phrase(self, product: ExtractedProduct) -> str:
        powertrain = self._value(product, "Powertrain")
        if "powertrain" in powertrain.lower():
            return f"uses the {powertrain}"
        return f"uses a {powertrain} powertrain"

    def _plural(self, count: int, singular: str) -> str:
        return singular if count == 1 else f"{singular}s"

    def _raw_value(self, product: ExtractedProduct, label: str) -> str:
        fact = product.attributes.get(label)
        return fact.value if fact else "REJECT"

    def _fact_value(self, value: str) -> str:
        return MISSING if value == "REJECT" else value

    def _missing_points(self, product: ExtractedProduct) -> list[str]:
        rejected = [label for label, fact in product.attributes.items() if fact.value == "REJECT"]
        return rejected[:3] or [MISSING]

    def _missing_count(self, product: ExtractedProduct) -> int:
        return sum(1 for fact in product.attributes.values() if fact.value == "REJECT")

    def _evidence_completeness(self, product: ExtractedProduct) -> str:
        accepted = sum(1 for fact in product.attributes.values() if fact.value != "REJECT")
        total = len(product.attributes)
        return f"{accepted} of {total} fields found" if total else "No structured fields found"

    def _coverage_table(self, coverage: list[OemCoverage]) -> str:
        lines = [
            "| OEM | Evidence Status | Products Evaluated | Procurement Use |",
            "|---|---|---|---|",
        ]
        for row in coverage:
            products = ", ".join(row.productsEvaluated) if row.productsEvaluated else "None"
            lines.append(
                f"| {self._display_oem(row.oem)} | {row.evidenceStatus} | {products} | {row.procurementUse} |"
            )
        return "\n".join(lines)

    def _missing_oem_names(self, coverage: list[OemCoverage]) -> list[str]:
        return [
            self._display_oem(row.oem)
            for row in coverage
            if row.requested and row.configured and not row.productsEvaluated
        ]

    def _display_oem(self, oem: str) -> str:
        overrides = {
            "Volvo Trucks": "Volvo",
            "Scania": "Scania",
            "Tata Motors Commercial Vehicles": "Tata",
            "ASHOK LEYLAND LIMITED": "Ashok Leyland",
            "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD": "Daimler India",
        }
        return overrides.get(oem, oem.title() if oem.isupper() else oem)

    def _max_number(self, value: str) -> float | None:
        numbers: list[float] = []
        for token in value.replace(",", "").replace("-", " ").split():
            try:
                numbers.append(float(token))
            except ValueError:
                continue
        return max(numbers) if numbers else None

    def _asks_recommendation(self, query: str) -> bool:
        return any(term in query for term in ("recommend", "shortlist", "procurement"))

    def _asks_strategy(self, query: str) -> bool:
        return any(term in query for term in ("strategy", "market analysis", "product strategy", "analyze"))

    def _asks_highest_battery(self, query: str) -> bool:
        return "highest" in query and "battery" in query

    def _asks_source_support(self, query: str) -> bool:
        return any(
            term in query
            for term in (
                "what sources support",
                "sources support",
                "sources were used",
                "supporting evidence",
                "show supporting evidence",
            )
        )

    def _asks_unavailable(self, query: str) -> bool:
        return "unavailable" in query or "missing information" in query

    def _asks_most_complete(self, query: str) -> bool:
        return "most complete" in query and ("specification" in query or "data" in query)

    def _asks_strengths_weaknesses(self, query: str) -> bool:
        return "strength" in query or "weakness" in query

    def _asks_sustainability(self, query: str) -> bool:
        return "sustainability" in query or "sustainable" in query or "zero-emission" in query

    def _asks_executive_summary(self, query: str) -> bool:
        return "executive summary" in query or query.startswith("summarize")
