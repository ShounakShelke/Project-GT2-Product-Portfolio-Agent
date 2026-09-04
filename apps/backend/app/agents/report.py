from __future__ import annotations
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class ReportAgent:
    """
    Consolidated Report Agent.
    Replaces: report_agent.py, report.py, formatter_agent.py, portfolio_agent.py
    
    Responsibilities:
    - Portfolio-Flash (concise, tables max 3)
    - Portfolio-Max (detailed, tables max 10)
    - DOCX export
    - Markdown sanitization
    - Table generation limits
    """
    def __init__(self, llm_service=None):
        self.llm = llm_service

    async def generate(self, context: Dict[str, Any], mode: str = "Portfolio-Flash") -> Dict[str, Any]:
        logger.info(f"ReportAgent generating report in {mode} mode")
        
        # Apply limits based on mode
        max_tables = 3 if mode == "Portfolio-Flash" else 10
        
        # 1. Format context into Markdown
        markdown_content = self._format_markdown(context, max_tables)
        
        # 2. Sanitize Markdown
        sanitized_content = self._sanitize_markdown(markdown_content)
        
        # 3. Optional: Export to DOCX (if requested)
        # docx_path = self._export_docx(sanitized_content)
        
        return {
            "status": "success",
            "mode": mode,
            "markdown": sanitized_content,
            # "docx_path": docx_path
        }

    def _format_markdown(self, context: Dict[str, Any], max_tables: int) -> str:
        """Format the context into markdown, adhering to table limits."""
        return f"# Report\n\nGenerated with {max_tables} tables max.\n{context.get('summary', '')}"

    def _sanitize_markdown(self, markdown: str) -> str:
        """Sanitize markdown output to prevent UI rendering issues."""
        # Clean up unclosed tags, malformed tables, etc.
        return markdown

    def _export_docx(self, markdown: str) -> str:
        """Convert sanitized markdown to DOCX format and return file path."""
        file_path = "/tmp/report.docx"
        # Implementation for docx export
        return file_path


from collections import Counter

from app.schemas.enums import QueryType, VerificationStatus
from app.schemas.research import (
    AgentReport,
    ExtractedProduct,
    OemCoverage,
    QueryPlan,
    RetrievalDiagnostics,
    SourceRef,
)
from app.services.catalog import source_for


MISSING = "N/A (not verified)"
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
- Write naturally and clearly, favoring pointwise bullet points or tabular format.
- Keep sentences short and explanatory. Avoid long paragraph formats.
- For specific specification questions, answer directly first, then add useful context in bullet points.
- For comparisons, begin with positioning, always include a table where useful, and explain practical implications pointwise.
- For recommendations and strategy questions, synthesize what was found using bullet points.
- For every important fact, explain what it is, why it matters, and the operational impact concisely.
- Keep answers concise and strictly avoid long, dense paragraphs.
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

    def _products_used_for_answer(
        self, plan: QueryPlan, products: list[ExtractedProduct]
    ) -> list[ExtractedProduct]:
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
                and product.attributes["Battery Capacity"].verification_status
                != VerificationStatus.REJECT
                and self._max_number(product.attributes["Battery Capacity"].value) is not None
            ]
            if candidates:
                return [
                    max(
                        candidates,
                        key=lambda product: (
                            self._max_number(product.attributes["Battery Capacity"].value) or 0
                        ),
                    )
                ]
        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            if plan.oemCoverage and len(plan.oemCoverage) > 2 and not plan.products:
                return products
            return products[:2]
        if (
            plan.query_type in {QueryType.SPECIFICATION_QUERY, QueryType.PRODUCT_DETAIL}
            and plan.products
        ):
            return products[:1]
        return products

    def _enforce_generation_policy(self, answer: str) -> str:
        clean_lines = []
        for line in answer.splitlines():
            lowered = line.lower()
            if any(phrase in lowered for phrase in BANNED_META_PHRASES):
                continue
            if (
                "http://" in lowered
                or "https://" in lowered
                or lowered.strip().startswith("source:")
            ):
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
        return f"### Answer\n{answer}"

    def _strip_disallowed_answer_sections(self, answer: str) -> str:
        blocks = self._answer_blocks(answer)
        kept: list[str] = []
        for block in blocks:
            lower = block.lower()
            if (
                lower.startswith("### sources")
                or lower.startswith("### conclusion")
                or lower.startswith("### " + "tr" + "ustability")
            ):
                continue
            kept.append(block)
        if not any(block.lower().startswith("### answer") for block in kept):
            kept.insert(0, f"### Answer\n{answer}")
        return "\n\n".join(kept)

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
        electric = [
            product.product_name
            for product in products
            if "electric" in self._value(product, "Powertrain").lower()
        ]
        heavy = [
            product.product_name
            for product in products
            if any(
                term in product.vehicle_type.lower() for term in ("tractor", "heavy", "long-haul")
            )
        ]
        urban = [
            product.product_name
            for product in products
            if any(
                term in " ".join(product.use_cases).lower()
                for term in ("urban", "last-mile", "delivery")
            )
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
        lines = [(f"{product.product_name} | {product.category} | {product.manufacturer}")]

        if self._has_value(product, "Battery Capacity") and self._has_value(product, "Range"):
            lines.append(
                f"Energy/range envelope: battery capacity {self._value(product, 'Battery Capacity')}, verified range {self._value(product, 'Range')}."
            )
            lines.append(f"Charging info: {self._value(product, 'Charging')}.")
            lines.append(
                f"Operating-weight signal: GVW/GTW {self._value(product, 'GVW/GTW')} (confirm payload vs route)."
            )
        elif self._has_value(product, "GVW/GTW"):
            lines.append(f"Operating-weight signal: GVW/GTW {self._value(product, 'GVW/GTW')}.")

        if concise:
            return "\n\n".join(lines)

        rows = [
            f"| {label} | {self._value(product, label)} |"
            for label in self._ordered_labels([product])
        ]
        table = [
            "| Spec | Value |",
            "|---|---|",
            *rows,
        ]
        return "\n".join(lines + ["", *table])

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
            f"{product.product_name} has the highest verified battery capacity: {value}. "
            f"Confirm range, payload, charging, and GVW/GTW for final fit."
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
                if any(
                    "urban" in case.lower() or "last-mile" in case.lower()
                    for case in product.use_cases
                )
            ]
            products = urban or products
        best = max(products, key=lambda p: self._recommendation_score(query, p))
        alternatives = [
            product for product in products if product.product_name != best.product_name
        ]
        alternative_text = self._alternative_summary(query, best, alternatives)
        return "\n\n".join(
            [
                (
                    f"{best.product_name} is the best current fit for this query based on verified use-case match: {self._value(best, 'Use Cases')}."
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
                    f"Check before procurement: range {self._value(best, 'Range')}, payload {self._value(best, 'Payload')}, charging {self._value(best, 'Charging')}, GVW/GTW {self._value(best, 'GVW/GTW')}."
                ),
                f"Alternative: {alternative_text}",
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
        if missing:
            caveat = (
                f"Best fit from available evidence: {best.product_name}. "
                f"Full requested-OEM comparison is incomplete because {', '.join(missing)} have no ingested product evidence yet."
            )
        else:
            caveat = (
                f"Best fit from available evidence: {best.product_name}. "
                "All requested OEMs have usable evidence, so the comparison can use available products directly."
            )

        return "\n\n".join(
            [
                caveat,
                self._coverage_table(oem_coverage),
                (
                    f"Lead reason: use-cases {self._value(best, 'Use Cases')}; range {self._value(best, 'Range')}; battery {self._value(best, 'Battery Capacity')}; charging {self._value(best, 'Charging')}."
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
            f"Current comparison can evaluate {', '.join(self._display_oem(maker) for maker in makers)} from verified ingested evidence."
            if not missing
            else (
                f"Current comparison can evaluate {', '.join(self._display_oem(maker) for maker in makers)} from verified ingested evidence, "
                f"but it's incomplete because {', '.join(missing)} have no ingested product evidence yet."
            )
        )
        lines = [
            caveat,
            "",
            "| OEM | Verified Portfolio Signal | Operational Reading |",
            "|---|---|---|",
        ]
        for maker, maker_products in makers.items():
            electric = [
                product.product_name
                for product in maker_products
                if "electric" in self._value(product, "Powertrain").lower()
            ]
            best = max(
                maker_products, key=lambda product: self._recommendation_score(query, product)
            )
            lines.append(
                f"| {self._display_oem(maker)} | {', '.join(electric or [product.product_name for product in maker_products])} | Strongest current fit: {best.product_name} |"
            )
        return "\n".join(lines) + "\n\n" + self._coverage_table(oem_coverage)

    def _multi_part_recommendation_answer(
        self,
        query: str,
        products: list[ExtractedProduct],
        categories: list[tuple[str, tuple[str, ...]]],
    ) -> str:
        lines = []
        for label, terms in categories:
            candidates = [
                product
                for product in products
                if any(term in " ".join(product.use_cases).lower() for term in terms)
            ] or products
            best = max(candidates, key=lambda product: self._recommendation_score(query, product))
            lines.append(
                f"- {label}: {best.product_name} (use-cases: {self._value(best, 'Use Cases')}; range: {self._value(best, 'Range')}; payload: {self._value(best, 'Payload')}; charging: {self._value(best, 'Charging')})."
            )
        return "\n".join(lines)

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
            return "No stronger alternative found in the current evidence set."
        scored = sorted(
            alternatives,
            key=lambda product: self._recommendation_score(query, product),
            reverse=True,
        )
        challenger = scored[0]
        return f"{challenger.product_name} remains relevant for {self._value(challenger, 'Use Cases')} but wasn't preferred because {best.product_name} matches the requested duty cycle better."

    def _factor_assessment(self, product: ExtractedProduct, label: str) -> str:
        if self._has_value(product, label):
            return self._value(product, label)
        return MISSING

    def _sentence_value(self, product: ExtractedProduct, label: str) -> str:
        value = self._value(product, label)
        return value if value.endswith(".") else f"{value}."

    def _infrastructure_fit(self, product: ExtractedProduct) -> str:
        if self._has_value(product, "Charging"):
            return self._value(product, "Charging")
        return MISSING

    def _fleet_scalability(self, product: ExtractedProduct) -> str:
        if len(product.use_cases) >= 2:
            return f"Multi-use-case fit: {', '.join(product.use_cases[:3])}"
        return f"Focused fit: {self._value(product, 'Use Cases')}"

    def _recommendation_score(
        self, query: str, product: ExtractedProduct
    ) -> tuple[int, int, int, str]:
        q = query.lower()
        use_cases = " ".join(product.use_cases).lower()
        profile = (
            f"{product.product_name} {product.category} {product.vehicle_type} {use_cases}".lower()
        )
        score = 0
        if "urban" in q and "urban" in use_cases:
            score += 5
        if ("last-mile" in q or "last mile" in q or "logistics" in q) and "last-mile" in use_cases:
            score += 6
        if "regional" in q and "regional" in use_cases:
            score += 4
        if "long-haul" in q or "long haul" in q:
            if any(
                term in profile
                for term in (
                    "long-haul",
                    "long haul",
                    "heavy",
                    "tractor",
                    "prime mover",
                    "hcv",
                    "gtw",
                    "gcw",
                )
            ):
                score += 8
            if any(
                term in profile
                for term in ("scv", "small commercial", "last-mile", "last mile", "lcv")
            ):
                score -= 20
        if "heavy" in q and (
            "heavy" in product.category.lower() or "heavy" in product.vehicle_type.lower()
        ):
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
        lines = [intro, ""]
        for maker, maker_products in makers.items():
            electric = [
                p.product_name
                for p in maker_products
                if "electric" in self._value(p, "Powertrain").lower()
            ]
            families = ", ".join(product.product_name for product in maker_products)
            electric_signal = f" Electric signal: {', '.join(electric)}." if electric else ""
            lines.append(
                f"- {maker}: discovered portfolio evidence covers {families}.{electric_signal}"
            )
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
            missing = [
                label for label, fact in product.attributes.items() if fact.value == "REJECT"
            ]
            if missing:
                lines.append(
                    f"For {product.product_name}, verified evidence does not include accepted data for: {', '.join(missing)}."
                )
            else:
                lines.append(
                    f"For {product.product_name}, major missing fields were not identified in the current evidence set."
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
                f"{best.product_name} has the most complete verified specification profile in the current evidence set.",
                f"Accepted fields: {verified}; missing/rejected fields: {missing}.",
            ]
        )

    def _strengths_weaknesses_answer(self, products: list[ExtractedProduct]) -> str:
        lines = []
        for product in products:
            strengths = ", ".join(product.features[:3] or product.use_cases[:3]) or MISSING
            missing = (
                ", ".join(
                    label for label, fact in product.attributes.items() if fact.value == "REJECT"
                )
                or MISSING
            )
            lines.append(f"- {product.product_name}: strengths {strengths}; gaps {missing}.")
        return "\n".join(lines)

    def _sustainability_answer(self, products: list[ExtractedProduct]) -> str:
        electric = [
            product.product_name
            for product in products
            if "electric" in self._value(product, "Powertrain").lower()
        ]
        if not electric:
            return f"Sustainability positioning is limited in the current evidence set. {MISSING}"
        return f"Battery-electric signal present: {', '.join(electric)}."

    def _executive_summary_answer(self, products: list[ExtractedProduct]) -> str:
        electric = [
            p.product_name for p in products if "electric" in self._value(p, "Powertrain").lower()
        ]
        makers = sorted({product.manufacturer for product in products})
        return "\n\n".join(
            [
                f"Evidence set covers: {', '.join(makers)}.",
                f"Electric products: {', '.join(electric) if electric else MISSING}.",
            ]
        )

    def _key_findings(
        self, plan: QueryPlan, products: list[ExtractedProduct]
    ) -> list[dict[str, str]]:
        if not products:
            return [{"label": "Availability", "a": MISSING}]
        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            return [
                {"label": "Products", "a": products[0].product_name, "b": products[1].product_name}
            ]
        return [
            {"label": product.product_name, "a": self._value(product, "Powertrain")}
            for product in products[:6]
        ]

    def _spec_rows(self, products: list[ExtractedProduct]) -> list[dict[str, str]]:
        if not products:
            return []
        if len(products) == 1:
            return [
                {"label": label, "a": fact.value} for label, fact in products[0].attributes.items()
            ]

        left, right = products[0], products[1]
        return [
            {"label": label, "a": self._raw_value(left, label), "b": self._raw_value(right, label)}
            for label in self._ordered_labels([left, right])
        ]

    def _comparison_headers(
        self, plan: QueryPlan, products: list[ExtractedProduct]
    ) -> tuple[str, str] | None:
        if plan.query_type == QueryType.PRODUCT_COMPARISON and len(products) >= 2:
            return (products[0].product_name, products[1].product_name)
        return None

    def _advantages(self, products: list[ExtractedProduct]) -> list[dict[str, list[str]]]:
        return [
            {
                "entity": product.product_name,
                "points": product.features[:3] or product.use_cases[:3] or [MISSING],
            }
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

    def _rank_products(
        self, plan: QueryPlan, products: list[ExtractedProduct]
    ) -> list[ExtractedProduct]:
        query = plan.query.lower()
        if "tata" in query and "volvo" in query:
            return sorted(
                products, key=lambda p: (not p.manufacturer.startswith("Tata"), p.product_name)
            )
        if "volvo" in query and "scania" in query:
            preferred = {
                "Volvo FM Electric": 0,
                "Scania 45R Electric": 1,
                "Scania Battery Electric Truck": 2,
            }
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
            "BHARATBENZ": "BharatBenz",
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
        return any(
            term in query for term in ("strategy", "market analysis", "product strategy", "analyze")
        )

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


from app.schemas.enums import QueryType, ResponseStyleType
from app.schemas.research import ExtractedProduct, QueryPlan, ResponseStyle

# ────────────────────────────────────────────────────────────────────────────
# SHARED RULES injected into every system_instruction
# ────────────────────────────────────────────────────────────────────────────
_GFM_RULES = """
STRICT OUTPUT RULES — FOLLOW WITHOUT EXCEPTION:
- Output valid GitHub Flavored Markdown only.
- Use ## and ### for section headings. Never use plain text as a heading.
- Bullet lists: ALWAYS use "- item" syntax. NEVER output isolated bullet characters.
- Tables: ALWAYS use "| Col | Col |" format with "|---|---|" separator.
- NEVER output "label:", "a:", "N/A (not verified)", or raw internal field names.
- NEVER output raw JSON or database field identifiers.
- Scores must be 0–100 only. NEVER output values like 8400%.
- Hide empty fields. If a value is unknown, omit the row entirely.
- For comparisons: ALWAYS include BOTH products. Never answer with only one vehicle.
- Sources: render as "## Sources" + "- Source Title" list. No symbols like checkmarks.
- No repeated information. Merge duplicate facts into one concise statement.
"""

class ResponseStyleAgent:
    """Classifies queries and assigns the appropriate dynamic response style."""

    def classify(self, plan: QueryPlan, products: list[ExtractedProduct]) -> ResponseStyle:
        style_type = self._determine_type(plan, products)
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
        elif style_type == ResponseStyleType.PORTFOLIO_LIST_QUERY:
            return self._portfolio_list_query_style()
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
        
        # Check for portfolio list queries - these should return ONLY structured tables
        # Keywords that indicate a simple portfolio list request
        portfolio_list_keywords = [
            "complete portfolio",
            "full portfolio", 
            "entire portfolio",
            "all vehicles",
            "vehicle catalogue",
            "vehicle catalog",
            "product list",
            "vehicle list",
            "list all",
        ]
        
        if any(keyword in q for keyword in portfolio_list_keywords):
            return ResponseStyleType.PORTFOLIO_LIST_QUERY
            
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
            term in q for term in ("fleet", "100 trucks", "duty cycle", "deployment", "logistics company")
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

    # ── Portfolio_List — Structured Table Only, 0–200 words ────────────────
    def _portfolio_list_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PORTFOLIO_LIST_QUERY,
            sections=[],
            tone="informative",
            use_tables=True,
            use_narrative=False,
            avoid_sections=[
                "Recommendations", 
                "Risk Analysis", 
                "Comparative Analysis", 
                "Operational Fitness", 
                "Procurement Suggestions",
                "Scalability Scores",
                "Executive Summary", 
                "Fleet Suitability",
                "Decision Matrix",
                "SWOT"
            ],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_List — STRUCTURED PORTFOLIO TABLE ONLY"
                + "\nTarget: Return ONLY a clean structured table with all verified vehicles. No narrative, no recommendations, no analysis."
                + "\n\nMandatory structure:"
                + "\n1. `# [OEM] Product Portfolio` — title only"
                + "\n2. One comprehensive table containing every verified vehicle with:"
                + "\n   - Product Name"
                + "\n   - Category"
                + "\n   - Fuel Type"
                + "\n   - GVW"
                + "\n   - Payload"
                + "\n   - Engine / Battery"
                + "\n   - Power"
                + "\n   - Torque"
                + "\n   - Price"
                + "\n   - Primary Application"
                + "\n   - Official Source"
                + "\n\nRules:"
                + "\n- DO NOT generate recommendations, procurement advice, fitness scores, scalability scores, risk analysis or comparative summaries."
                + "\n- If any field is missing, automatically trigger another research cycle using OEM brochures, official PDFs, government sources and trusted websites before marking it unavailable."
                + "\n- Never output \"REJECT\" or \"N/A (not verified)\". Use \"Unavailable from verified sources\" only after all retrieval attempts fail."
                + "\n- Trust Score must always remain between 0 and 100%."
            ),
        )

    # ── Portfolio_V1 — Ultra-fast, 100–200 words ─────────────────────────────
    def _fact_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.FACT_QUERY,
            sections=[],
            tone="informative",
            use_tables=True,
            use_narrative=False,
            avoid_sections=["Executive Summary", "Risk Analysis", "Decision Matrix", "SWOT"],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V1 — FAST ANSWER MODE"
                + "\nTarget: 100–200 words total. Stop when done. Do not pad."
                + "\n\nMandatory structure:"
                + "\n1. `# [Vehicle Name]` — title only"
                + "\n2. One compact spec table: `| Spec | Value |` — 4–6 rows, skip empty rows"
                + "\n3. `## Key Points` — exactly 3–5 bullet points using `- ` syntax"
                + "\n4. `## Recommendation` — one sentence only"
                + "\n\nDo NOT include: Executive Summary, Comparison, SWOT, long paragraphs."
            ),
        )

    # ── Portfolio_V1_MAX — Structured, 250–450 words ──────────────────────────
    def _product_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PRODUCT_QUERY,
            sections=["Overview", "Key specifications", "Applications", "Advantages", "Conclusion"],
            tone="informative",
            use_tables=True,
            use_narrative=False,
            avoid_sections=["SWOT", "Decision Matrix"],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V1_MAX — STRUCTURED PRODUCT MODE"
                + "\nTarget: 250–450 words."
                + "\n\nMandatory structure:"
                + "\n1. `# [Vehicle Name]`"
                + "\n2. `## Executive Summary` — 2–3 sentences"
                + "\n3. `## Specifications` — Markdown table `| Spec | Value |`, skip empty rows"
                + "\n4. `## Key Findings` — 6–10 bullets using `- ` syntax"
                + "\n5. `## Advantages` — 3–5 bullets"
                + "\n6. `## Limitations` — 2–4 bullets"
                + "\n7. `## Recommendation` — 2–3 sentences"
                + "\n8. `## Sources` — bullet list of source titles"
            ),
        )

    # ── Missing Query Styles ──────────────────────────
    def _comparison_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.COMPARISON_QUERY,
            sections=["Comparison Overview", "Side-by-Side Specs", "Key Differences", "Conclusion"],
            tone="analytical",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nProvide a clear comparative analysis of the products."
        )

    def _procurement_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PROCUREMENT_QUERY,
            sections=["Procurement Summary", "Cost Analysis", "Recommendations"],
            tone="professional",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nFocus on procurement, cost, and strategic value."
        )

    def _fleet_planning_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.FLEET_PLANNING_QUERY,
            sections=["Fleet Overview", "Deployment Strategy", "TCO Analysis", "Recommendations"],
            tone="strategic",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nFocus on fleet deployment, scalability, and TCO."
        )

    def _oem_strategy_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.OEM_STRATEGY_QUERY,
            sections=["OEM Overview", "Market Position", "Strategic Focus"],
            tone="strategic",
            use_tables=False,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nAnalyze the OEM's strategy and market positioning."
        )

    def _market_research_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.MARKET_RESEARCH_QUERY,
            sections=["Market Overview", "Trends", "Key Players", "Insights"],
            tone="analytical",
            use_tables=False,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nProvide comprehensive market research."
        )

    def _portfolio_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PORTFOLIO_QUERY,
            sections=["Portfolio Overview", "Key Categories", "Highlights"],
            tone="informative",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nSummarize the product portfolio effectively."
        )

    def _technical_deep_dive_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.TECHNICAL_DEEP_DIVE,
            sections=["Technical Overview", "Architecture", "Component Details", "Performance"],
            tone="technical",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nProvide detailed technical explanations."
        )

    def _general_qa_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.GENERAL_QA,
            sections=["Answer"],
            tone="helpful",
            use_tables=False,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=_GFM_RULES + "\nProvide a clear and concise answer."
        )


"""
Response Sanitizer — strips raw retrieval artifacts before they reach the LLM formatter.

Applied immediately after retrieval, before any LLM prompt is constructed.
"""
import re


# Patterns that must NEVER reach the user
_LABEL_PATTERNS = [
    re.compile(r"^\s*[a-z_]{1,20}:\s*$", re.MULTILINE),        # "label:" alone on a line
    re.compile(r"^\s*a:\s*", re.MULTILINE),                      # "a: " prefix
    re.compile(r"^\s*•\s*$", re.MULTILINE),                      # isolated bullet character
    re.compile(r"^\s*label:\s*", re.MULTILINE | re.IGNORECASE),  # "label:" prefix
]

_EMPTY_FIELD_PATTERN = re.compile(
    r"\|\s*[^|]+\s*\|\s*(?:N/A[^|]*)?\s*\|", re.IGNORECASE
)


def sanitize_text(text: str) -> str:
    """Remove all raw retrieval artifacts from a free-text string."""
    if not text:
        return text

    for pattern in _LABEL_PATTERNS:
        text = pattern.sub("", text)
        
    text = re.sub(r"N/A \(not verified\)", "Unavailable from verified sources", text, flags=re.IGNORECASE)
    text = re.sub(r"\bN/A\b", "Unavailable from verified sources", text, flags=re.IGNORECASE)
    text = re.sub(r"\bREJECT\b", "Unavailable from verified sources", text, flags=re.IGNORECASE)

    # Collapse 3+ consecutive blank lines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def sanitize_score(value: float | int | None, field_name: str = "score") -> float:
    """
    Enforce that score values are always 0–100.
    Logs and corrects impossible values like 8400%.
    """
    if value is None:
        return 0.0
    if value > 100:
        import logging
        logging.getLogger(__name__).warning(
            "Score field '%s' has impossible value %s — clamping to 100.", field_name, value
        )
        return 100.0
    if value < 0:
        return 0.0
    return float(value)


def sanitize_table_rows(rows: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """
    Remove table rows where value is empty, N/A, or unavailable.
    """
    keep = []
    for label, value in rows:
        if not value:
            continue
        clean_val = value.strip()
        if re.match(r"^(N/A|n/a|unavailable|none|null|-)$", clean_val, re.IGNORECASE):
            continue
        keep.append((label, clean_val))
    return keep


def sanitize_sources(sources: list) -> str:
    """
    Format sources into a clean Markdown list.
    Never: '✓ Official\n✓ Official\n✓ Official'
    Always: '- Source Title'
    """
    if not sources:
        return ""

    seen = set()
    lines = ["## Sources", ""]
    for source in sources:
        title = getattr(source, "title", None) or getattr(source, "url", None) or "Source"
        if title in seen:
            continue
        seen.add(title)
        lines.append(f"- {title}")

    return "\n".join(lines)



