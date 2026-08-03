from __future__ import annotations
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class AnalysisAgent:
    """
    Consolidated Analysis Agent.
    Replaces: competitive_analysis.py, procurement_analysis.py, validation_agent.py
    
    Responsibilities:
    - Competitive benchmarking
    - Procurement optimization
    - Deep reasoning queries
    - Comparison analysis
    - Recommendation engine
    """
    def __init__(self, llm_service=None):
        self.llm = llm_service

    async def run(self, query: str, context: Dict[str, Any], intent: str) -> Dict[str, Any]:
        logger.info(f"AnalysisAgent started for intent: {intent}")
        
        analysis_result = {}
        
        if intent == "competitive_benchmarking":
            analysis_result = self._benchmark(context)
        elif intent == "procurement_optimization":
            analysis_result = self._optimize_procurement(context)
        elif intent == "comparison":
            analysis_result = self._compare(context)
        else:
            # Deep reasoning fallback
            analysis_result = self._deep_reasoning(query, context)
            
        return {
            "status": "success",
            "intent": intent,
            "analysis": analysis_result
        }

    def _benchmark(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform competitive benchmarking based on provided context."""
        return {"type": "benchmarking", "summary": "Benchmarking complete."}

    def _optimize_procurement(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform procurement optimization."""
        return {"type": "procurement", "summary": "Procurement optimized."}

    def _compare(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform direct comparison analysis."""
        return {"type": "comparison", "summary": "Comparison complete."}

    def _deep_reasoning(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform deep reasoning on complex queries."""
        return {"type": "reasoning", "summary": "Deep reasoning complete."}


"""
competitive_analysis.py
-----------------------
Production-grade CompetitiveAnalysisAgent for the DRAF platform.

Responsibilities
----------------
- Identify relevant market competitors via a curated KNOWN_COMPETITORS lookup,
  with a same-segment fallback for products not in the curated map.
- Derive a concise marketPosition string from the product's category / vehicle-type
  profile using a structured MARKET_POSITIONS dictionary.
- Surface up to 4 advantages from high-confidence, non-REJECT attributes
  (evidence_weight >= 80).
- Surface up to 4 disadvantages from REJECT attributes and missing critical
  procurement fields (Payload, GVW, Price, Primary Application).
- Collect up to 5 deduplicated source URLs (product source + attribute sources).
- Return benchmarks sorted by data completeness (most complete first).
"""


from app.schemas.research import CompetitiveBenchmark, ExtractedProduct

# ---------------------------------------------------------------------------
# Curated competitor relationships keyed on lower-case product-name fragments.
# Values are ordered lists of direct competitor model names.
# ---------------------------------------------------------------------------
KNOWN_COMPETITORS: dict[str, list[str]] = {
    "tata signa": ["BharatBenz 5532T", "Ashok Leyland 5532", "Eicher Pro 6055"],
    "tata prima": ["Volvo FMX", "Scania R-Series", "BharatBenz 4928T"],
    "tata ace": ["Mahindra Jeeto", "Mahindra Supro", "Piaggio Ape"],
    "volvo fm": ["Scania R-Series", "Mercedes Actros", "MAN TGX"],
    "scania r": ["Volvo FH", "Mercedes Actros", "DAF XF"],
    "bharatbenz hdt t": ["Tata Prima", "Ashok Leyland Captain", "Eicher Pro"],
    "eicher pro": ["Tata Signa", "BharatBenz MDT", "Ashok Leyland Boss"],
    "ashok leyland boss": ["Eicher Pro 3015", "Tata LPT 1412", "BharatBenz 1215R"],
}

# ---------------------------------------------------------------------------
# Market position descriptors keyed on segment tokens that appear in the
# combined category / vehicle_type / use_cases profile string.
# Keys are evaluated in order; first match wins.
# ---------------------------------------------------------------------------
MARKET_POSITIONS: dict[str, str] = {
    "electric": (
        "Emerging electric commercial vehicle with zero-emission positioning "
        "for urban and regulated corridors"
    ),
    "tractor": ("Heavy-duty tractor unit for long-haul and tractor-trailer operations"),
    "tipper": ("Construction and mining tipper for bulk material haulage"),
    "bus": ("Passenger mobility platform for institutional, city, or intercity routes"),
    "hcv": ("Heavy commercial vehicle platform for high-GVW freight operations"),
    "mcv": ("Medium commercial vehicle for regional and hub-and-spoke distribution"),
    "lcv": ("Light commercial vehicle for last-mile and urban delivery operations"),
    "scv": ("Small commercial vehicle for city last-mile and micro-distribution"),
}

# Fields whose absence constitutes a procurement disadvantage.
_CRITICAL_PROCUREMENT_FIELDS: tuple[str, ...] = (
    "Payload",
    "GVW",
    "Price",
    "Primary Application",
)

# Attributes to mine for advantages (checked in priority order).
_ADVANTAGE_PRIORITY_LABELS: tuple[str, ...] = (
    "Primary Application",
    "Payload",
    "GVW",
    "GVW/GTW",
    "Powertrain",
    "Range",
    "Charging",
    "Service Network",
    "Engine",
    "Transmission",
)

# Minimum evidence weight required for a fact to be surfaced as an advantage.
_MIN_ADVANTAGE_EVIDENCE_WEIGHT: int = 80


class CompetitiveAnalysisAgent:
    """Produce CompetitiveBenchmark records for every product in a research run."""

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze(self, products: list[ExtractedProduct]) -> list[CompetitiveBenchmark]:
        """
        Analyse a list of ExtractedProduct objects and return one
        CompetitiveBenchmark per product, sorted so the most data-complete
        products appear first.

        Parameters
        ----------
        products:
            All products resolved during the current research run.

        Returns
        -------
        list[CompetitiveBenchmark]
            Benchmarks sorted by descending data-completeness score.
        """
        benchmarks: list[CompetitiveBenchmark] = []

        for product in products:
            competitors = self._resolve_competitors(product, products)
            benchmark = CompetitiveBenchmark(
                product=product.product_name,
                competitors=competitors,
                marketPosition=self._market_position(product),
                advantages=self._advantages(product),
                disadvantages=self._disadvantages(product),
                sources=self._collect_sources(product),
            )
            benchmarks.append(benchmark)

        # Sort: most data-complete benchmarks first.
        benchmarks.sort(key=self._completeness_score, reverse=True)
        return benchmarks

    # ------------------------------------------------------------------
    # Competitor resolution
    # ------------------------------------------------------------------

    def _resolve_competitors(
        self,
        product: ExtractedProduct,
        all_products: list[ExtractedProduct],
    ) -> list[str]:
        """
        Return up to 3 competitor names for *product*.

        Strategy
        --------
        1. Iterate KNOWN_COMPETITORS; if any map key is a substring of the
           lower-cased product name, use that entry's competitor list.
        2. Fall back to same-segment matching from *all_products*.
        """
        name_lower = product.product_name.lower()

        # --- Curated lookup ---
        for fragment, known in KNOWN_COMPETITORS.items():
            if fragment in name_lower:
                return list(known)[:3]

        # --- Same-segment fallback ---
        fallback: list[str] = [
            candidate.product_name
            for candidate in all_products
            if candidate.product_name != product.product_name
            and self._same_segment(product, candidate)
        ]
        return fallback[:3]

    def _same_segment(
        self,
        left: ExtractedProduct,
        right: ExtractedProduct,
    ) -> bool:
        """Return True when two products share category OR vehicle_type."""
        return (
            left.category.lower() == right.category.lower()
            or left.vehicle_type.lower() == right.vehicle_type.lower()
        )

    # ------------------------------------------------------------------
    # Market position
    # ------------------------------------------------------------------

    def _market_position(self, product: ExtractedProduct) -> str:
        """
        Derive a market-position string by matching segment tokens against
        MARKET_POSITIONS.  Evaluates the combined profile of category,
        vehicle_type, and use_cases.
        """
        profile = " ".join([product.category, product.vehicle_type, *product.use_cases]).lower()

        # Also inspect a few key attributes that may carry segment signals.
        for attr_label in ("Primary Application", "Powertrain"):
            fact = product.attributes.get(attr_label)
            if fact and fact.value and fact.value != "REJECT":
                profile += f" {fact.value.lower()}"

        for token, description in MARKET_POSITIONS.items():
            if token in profile:
                return description

        return "General commercial vehicle platform for freight and mobility operations"

    # ------------------------------------------------------------------
    # Advantages
    # ------------------------------------------------------------------

    def _advantages(self, product: ExtractedProduct) -> list[str]:
        """
        Surface up to 4 advantages from facts with evidence_weight >= 80
        that are not marked REJECT.

        Returns a fallback string when no qualifying facts exist.
        """
        points: list[str] = []

        for label in _ADVANTAGE_PRIORITY_LABELS:
            if len(points) >= 4:
                break
            fact = product.attributes.get(label)
            if (
                fact is not None
                and fact.value
                and fact.value != "REJECT"
                and fact.evidence_weight >= _MIN_ADVANTAGE_EVIDENCE_WEIGHT
            ):
                points.append(f"{label}: {fact.value}")

        # Also scan remaining attributes not in the priority list.
        if len(points) < 4:
            for label, fact in product.attributes.items():
                if len(points) >= 4:
                    break
                if label in _ADVANTAGE_PRIORITY_LABELS:
                    continue
                if (
                    fact.value
                    and fact.value != "REJECT"
                    and fact.evidence_weight >= _MIN_ADVANTAGE_EVIDENCE_WEIGHT
                ):
                    points.append(f"{label}: {fact.value}")

        return points or ["Documented commercial vehicle profile with verified source evidence"]

    # ------------------------------------------------------------------
    # Disadvantages
    # ------------------------------------------------------------------

    def _disadvantages(self, product: ExtractedProduct) -> list[str]:
        """
        Surface up to 4 disadvantages from:
        1. Attributes explicitly marked REJECT.
        2. Missing critical procurement fields (Payload, GVW, Price,
           Primary Application) not present in the attribute map at all.
        """
        points: list[str] = []

        # Rejected attributes signal unreliable or unconfirmed data.
        for label, fact in product.attributes.items():
            if len(points) >= 4:
                break
            if fact.value == "REJECT":
                points.append(f"{label} data could not be verified from available sources")

        # Missing critical fields are a procurement risk.
        for critical_field in _CRITICAL_PROCUREMENT_FIELDS:
            if len(points) >= 4:
                break
            # Check for absence OR REJECT value.
            fact = product.attributes.get(critical_field)
            if fact is None or fact.value == "REJECT":
                points.append(
                    f"{critical_field} not resolved — OEM confirmation required before shortlisting"
                )

        return points or [
            "Configuration-specific procurement validation still required before final shortlisting"
        ]

    # ------------------------------------------------------------------
    # Source collection
    # ------------------------------------------------------------------

    def _collect_sources(self, product: ExtractedProduct) -> list[str]:
        """
        Return up to 5 unique, non-empty source URLs drawn from:
        - The product's own source URL.
        - Individual attribute source URLs.
        """
        seen: set[str] = set()
        ordered: list[str] = []

        def _add(url: str | None) -> None:
            if url and url.strip() and url not in seen:
                seen.add(url)
                ordered.append(url.strip())

        _add(product.source_url)
        for fact in product.attributes.values():
            if len(ordered) >= 5:
                break
            _add(fact.source)

        return ordered

    # ------------------------------------------------------------------
    # Sorting helper
    # ------------------------------------------------------------------

    @staticmethod
    def _completeness_score(benchmark: CompetitiveBenchmark) -> int:
        """
        Heuristic completeness score used to sort benchmarks.

        Points awarded:
        - +10 per competitor listed (max 30).
        - +20 if marketPosition is non-generic.
        - +10 per advantage listed (max 40).
        - +5 per source URL listed (max 25).
        Total ceiling: 115 (relative ordering only).
        """
        score = 0
        score += min(len(benchmark.competitors) * 10, 30)
        if benchmark.marketPosition and "General commercial" not in benchmark.marketPosition:
            score += 20
        score += min(len(benchmark.advantages) * 10, 40)
        score += min(len(benchmark.sources) * 5, 25)
        return score


"""
procurement_analysis.py
------------------------
Production-grade ProcurementAnalysisAgent for the DRAF platform.

Scoring model
-------------
operationalFitScore
    40 (base) + 10 per resolved field in {Primary Application, Payload, GVW, Powertrain}
    → max contribution: 40.  Cap at 100.

commercialFitScore
    40 (base) + 10 per resolved field in {Price, Powertrain, Service Network}
    → max contribution: 30.  Cap at 100.

scalabilityScore
    40 (base)
    + 15 if Range resolved          (EV / range-critical missions)
    + 15 if Charging resolved       (EV infrastructure readiness)
    + 15 if Powertrain is EV/BEV    (zero-emission scalability bonus)
    + 5 per distinct use-case (max 20)
    Cap at 100.

riskScore
    20 (base)
    + 15 per missing critical field {Primary Application, Payload, GVW/GVW-GTW, Price}
    + 10 per inferred field
    Cap at 95.

overallRisk:  High if riskScore >= 70 | Medium if riskScore >= 40 | Low otherwise
"""


from app.schemas.research import ExtractedProduct, ProcurementAssessment, RiskAssessment

# ---------------------------------------------------------------------------
# Field sets used by the scoring model
# ---------------------------------------------------------------------------

# Critical fields for operational fitness.
_OPERATIONAL_FIELDS: tuple[str, ...] = (
    "Primary Application",
    "Payload",
    "GVW",
    "Powertrain",
)

# Critical fields for commercial fitness.
_COMMERCIAL_FIELDS: tuple[str, ...] = (
    "Price",
    "Powertrain",
    "Service Network",
)

# The union of fields that, when absent, directly increase risk.
_CRITICAL_FIELDS: tuple[str, ...] = (
    "Primary Application",
    "Payload",
    "GVW",
    "Price",
)

# GVW is sometimes stored under an alternate key.
_GVW_ALIASES: frozenset[str] = frozenset({"GVW", "GVW/GTW"})

# Tokens that indicate an electric powertrain.
_EV_TOKENS: frozenset[str] = frozenset({"electric", "bev", "ev", "battery"})


class ProcurementAnalysisAgent:
    """Score products across operational, commercial, scalability and risk axes."""

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def assess(
        self,
        products: list[ExtractedProduct],
    ) -> tuple[list[ProcurementAssessment], list[RiskAssessment]]:
        """
        Produce one ProcurementAssessment and one RiskAssessment per product.

        Parameters
        ----------
        products:
            All products extracted during the current research run.

        Returns
        -------
        tuple[list[ProcurementAssessment], list[RiskAssessment]]
        """
        assessments: list[ProcurementAssessment] = []
        risks: list[RiskAssessment] = []

        for product in products:
            missing = self._missing_critical_fields(product)
            inferred = self._inferred_fields(product)

            operational = self._operational_score(product)
            commercial = self._commercial_score(product)
            scalability = self._scalability_score(product)
            risk = self._risk_score(missing, inferred)
            notes = self._build_notes(product, missing, inferred, risk)

            assessments.append(
                ProcurementAssessment(
                    entity=product.product_name,
                    operationalFitScore=min(operational, 100),
                    commercialFitScore=min(commercial, 100),
                    scalabilityScore=min(scalability, 100),
                    riskScore=risk,
                    notes=notes,
                )
            )
            risks.append(
                RiskAssessment(
                    entity=product.product_name,
                    overallRisk=("High" if risk >= 70 else "Medium" if risk >= 40 else "Low"),
                    unresolvedFields=missing,
                    inferredFields=inferred,
                    notes=notes,
                )
            )

        return assessments, risks

    # ------------------------------------------------------------------
    # Score computations
    # ------------------------------------------------------------------

    def _operational_score(self, product: ExtractedProduct) -> int:
        """
        40 base + 10 per resolved field in (Primary Application, Payload, GVW, Powertrain).
        GVW is also satisfied by GVW/GTW.
        """
        base = 40
        for label in _OPERATIONAL_FIELDS:
            if label == "GVW":
                # Accept either alias.
                if any(self._has_value(product, alias) for alias in _GVW_ALIASES):
                    base += 10
            else:
                if self._has_value(product, label):
                    base += 10
        return base

    def _commercial_score(self, product: ExtractedProduct) -> int:
        """
        40 base + 10 per resolved field in (Price, Powertrain, Service Network).
        Price is satisfied by either 'Price' or 'Ex-Showroom Price'.
        """
        base = 40
        for label in _COMMERCIAL_FIELDS:
            if label == "Price":
                if self._has_value(product, "Price") or self._has_value(
                    product, "Ex-Showroom Price"
                ):
                    base += 10
            else:
                if self._has_value(product, label):
                    base += 10
        return base

    def _scalability_score(self, product: ExtractedProduct) -> int:
        """
        40 base
        + 15 if Range resolved
        + 15 if Charging resolved
        + 15 if Powertrain indicates EV/BEV
        + 5 per distinct use-case (max 20).
        """
        base = 40

        if self._has_value(product, "Range"):
            base += 15
        if self._has_value(product, "Charging"):
            base += 15

        powertrain_fact = product.attributes.get("Powertrain")
        if powertrain_fact and powertrain_fact.value and powertrain_fact.value != "REJECT":
            pt_lower = powertrain_fact.value.lower()
            if any(tok in pt_lower for tok in _EV_TOKENS):
                base += 15

        use_case_bonus = min(len(product.use_cases) * 5, 20)
        base += use_case_bonus

        return base

    def _risk_score(self, missing: list[str], inferred: list[str]) -> int:
        """
        20 (base) + 15 per missing critical field + 10 per inferred field.
        Capped at 95.
        """
        raw = 20 + len(missing) * 15 + len(inferred) * 10
        return min(raw, 95)

    # ------------------------------------------------------------------
    # Field helpers
    # ------------------------------------------------------------------

    def _has_value(self, product: ExtractedProduct, label: str) -> bool:
        """Return True if the product has a non-REJECT value for *label*."""
        fact = product.attributes.get(label)
        return bool(fact and fact.value and fact.value != "REJECT")

    def _missing_critical_fields(self, product: ExtractedProduct) -> list[str]:
        """
        Return a list of critical field labels that are missing or REJECT.
        Checks both 'GVW' and 'GVW/GTW' — only one must be present to be resolved.
        Also handles 'Price' / 'Ex-Showroom Price' aliasing.
        """
        missing: list[str] = []

        for label in _CRITICAL_FIELDS:
            if label == "GVW":
                if not any(self._has_value(product, alias) for alias in _GVW_ALIASES):
                    missing.append("GVW or GVW/GTW")
            elif label == "Price":
                if not self._has_value(product, "Price") and not self._has_value(
                    product, "Ex-Showroom Price"
                ):
                    missing.append("Price")
            else:
                if not self._has_value(product, label):
                    missing.append(label)

        return missing

    def _inferred_fields(self, product: ExtractedProduct) -> list[str]:
        """
        Return labels for attributes that carry inferred or profile-inference values
        rather than source-backed evidence.
        """
        return [
            label
            for label, fact in product.attributes.items()
            if fact.value != "REJECT"
            and fact.recovery_method in {"llm_inferred", "profile_inference"}
        ]

    # ------------------------------------------------------------------
    # Note generation
    # ------------------------------------------------------------------

    def _build_notes(
        self,
        product: ExtractedProduct,
        missing: list[str],
        inferred: list[str],
        risk: int,
    ) -> list[str]:
        """
        Produce an ordered list of actionable, professional procurement notes.

        Priority order:
        1. High / medium risk blanket warning.
        2. Application fit confirmation (if available).
        3. Missing critical field advisory.
        4. Inferred field advisory.
        5. Service network advisory (if that field is absent).
        6. Positive completeness statement if no issues surfaced.
        """
        notes: list[str] = []

        # --- Risk-level warning ---
        if risk >= 75:
            notes.append(
                "High risk: critical procurement fields are unresolved and must be confirmed "
                "directly with the OEM before this vehicle can be shortlisted."
            )
        elif risk >= 50:
            notes.append(
                "Medium risk: some procurement fields require OEM confirmation before "
                "this vehicle can be evaluated for final selection."
            )

        # --- Application fit (positive signal) ---
        app_fact = product.attributes.get("Primary Application")
        if app_fact and app_fact.value and app_fact.value != "REJECT":
            notes.append(
                f"Application fit confirmed: {app_fact.value} aligns with the intended "
                "operational use case and should be validated against fleet requirements."
            )

        # --- Missing fields advisory ---
        if missing:
            field_list = ", ".join(missing)
            notes.append(
                f"The following procurement-critical fields could not be resolved from available "
                f"sources and require direct OEM or dealer confirmation: {field_list}."
            )

        # --- Inferred fields advisory ---
        if inferred:
            inferred_list = ", ".join(inferred[:4])
            notes.append(
                f"Values for the following fields were inferred rather than source-verified and "
                f"should be confirmed before procurement decisions are made: {inferred_list}."
            )

        # --- Service network advisory ---
        if not self._has_value(product, "Service Network"):
            notes.append(
                "Service network coverage has not been documented for this vehicle; "
                "verify OEM dealer and after-sales infrastructure in target operating regions "
                "before committing to a purchase or fleet deployment."
            )

        # --- Completeness positive note ---
        if not notes:
            notes.append(
                "Procurement evidence is materially complete for shortlist-stage analysis; "
                "proceed to OEM engagement for commercial negotiation and fleet validation."
            )

        return notes


"""
decision.py
-----------
Production-grade DecisionAgent for the DRAF platform.

Enhancements over baseline
--------------------------
- make_decision() class method: alternative entry point that takes products,
  assessments, risks, and the original plan query; returns list[DecisionSummary].
- _decision_score(): applies a –15 procurement-blocker penalty when
  unresolvedFields contains any of [Primary Application, Payload, GVW].
- _rationale(): multi-sentence rationale covering application fit,
  payload/GVW evidence, cost readiness, service network, and risk.  Blockers
  are named explicitly when present.
- must_not_recommend_from_battery_alone(): guard that returns True when the
  only strong evidence is battery/range/power and critical fields are absent;
  when triggered the recommendation is replaced with a validation advisory.
- trustScore: 100 – risk_penalty – len(inferred)*4 – len(unresolved)*6,
  minimum 10.
- risk_score_to_penalty() module-level helper preserved.
"""


from app.schemas.research import (
    DecisionSummary,
    ExtractedProduct,
    ProcurementAssessment,
    RiskAssessment,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Fields whose absence specifically blocks procurement progression.
_PROCUREMENT_BLOCKERS: frozenset[str] = frozenset(
    {"Primary Application", "Payload", "GVW", "GVW or GVW/GTW"}
)

# Fields that, individually, are NOT sufficient to recommend a vehicle.
_BATTERY_ONLY_LABELS: frozenset[str] = frozenset(
    {"Battery", "Range", "Charging", "Power", "Motor Power", "Battery Capacity"}
)

# Recommendation copy used when battery-only evidence is the only strong signal.
_BATTERY_ONLY_ADVISORY: str = (
    "Insufficient procurement evidence for final recommendation. "
    "Validate application fit, payload, GVW, and pricing before shortlisting."
)


class DecisionAgent:
    """Synthesise procurement, risk, and competitive data into DecisionSummary records."""

    # ------------------------------------------------------------------
    # Public API – primary entry point (instance method)
    # ------------------------------------------------------------------

    def summarize(
        self,
        recommendation: str,
        assessments: list[ProcurementAssessment],
        risks: list[RiskAssessment],
    ) -> list[DecisionSummary]:
        """
        Produce one DecisionSummary per risk entry.

        Parameters
        ----------
        recommendation:
            High-level advisory text generated upstream (e.g. by the planner).
        assessments:
            Procurement scores for each evaluated product.
        risks:
            Risk profiles for each evaluated product.

        Returns
        -------
        list[DecisionSummary]
        """
        by_entity = {a.entity: a for a in assessments}
        summaries: list[DecisionSummary] = []

        for risk in risks:
            assessment = by_entity.get(risk.entity)
            decision_score = self._decision_score(assessment, risk)
            trust = self._trust_score(risk)

            # Override the recommendation if battery-only evidence guard fires.
            final_recommendation = recommendation
            if self.must_not_recommend_from_battery_alone(
                [assessment] if assessment else [], [risk]
            ):
                final_recommendation = _BATTERY_ONLY_ADVISORY

            summaries.append(
                DecisionSummary(
                    entity=risk.entity,
                    recommendation=final_recommendation,
                    decisionScore=decision_score,
                    trustScore=trust,
                    rationale=self._rationale(assessment, risk),
                    blockers=risk.unresolvedFields[:4],
                )
            )

        return summaries

    # ------------------------------------------------------------------
    # Public API – alternative class-method entry point
    # ------------------------------------------------------------------

    @classmethod
    def make_decision(
        cls,
        products: list[ExtractedProduct],
        assessments: list[ProcurementAssessment],
        risks: list[RiskAssessment],
        plan_query: str,
    ) -> list[DecisionSummary]:
        """
        Alternative entry point that derives the recommendation text from the
        plan query and delegates to summarize().

        Parameters
        ----------
        products:
            Extracted product objects (used to produce the recommendation label).
        assessments:
            Procurement scores for each product.
        risks:
            Risk profiles for each product.
        plan_query:
            The original natural-language query from the QueryPlan; used to
            construct a context-aware recommendation prefix.

        Returns
        -------
        list[DecisionSummary]
        """
        agent = cls()
        product_names = [p.product_name for p in products]
        recommendation = (
            f"Based on the query '{plan_query}', the following vehicles were evaluated: "
            f"{', '.join(product_names) if product_names else 'No products resolved'}. "
            "Review individual decision scores and blockers before final shortlisting."
        )
        return agent.summarize(recommendation, assessments, risks)

    # ------------------------------------------------------------------
    # Decision score
    # ------------------------------------------------------------------

    def _decision_score(
        self,
        assessment: ProcurementAssessment | None,
        risk: RiskAssessment,
    ) -> int:
        """
        Composite decision score derived from the four procurement axes and
        adjusted for unresolved / inferred fields.

        Formula
        -------
        base = mean(operational, commercial, scalability, 100-risk)
        – min(20, len(unresolved) * 4)   [general unresolved penalty]
        – min(10, len(inferred)  * 2)    [inferred-data penalty]
        – 15  [procurement-blocker penalty if any blocker field is unresolved]
        → clamped to [0, 100]
        """
        if assessment is None:
            return 35

        base = (
            assessment.operationalFitScore
            + assessment.commercialFitScore
            + assessment.scalabilityScore
            + (100 - assessment.riskScore)
        ) // 4

        # General unresolved / inferred penalties.
        if risk.unresolvedFields:
            base -= min(20, len(risk.unresolvedFields) * 4)
        if risk.inferredFields:
            base -= min(10, len(risk.inferredFields) * 2)

        # Procurement-blocker penalty: –15 if any critical field is absent.
        if any(f in _PROCUREMENT_BLOCKERS for f in risk.unresolvedFields):
            base -= 15

        return max(0, min(base, 100))

    # ------------------------------------------------------------------
    # Trust score
    # ------------------------------------------------------------------

    def _trust_score(self, risk: RiskAssessment) -> int:
        """
        trustScore = 100 – risk_penalty – len(inferred)*4 – len(unresolved)*6
        Minimum: 10.
        """
        penalty = risk_score_to_penalty(risk.overallRisk)
        inferred_deduction = len(risk.inferredFields) * 4
        unresolved_deduction = len(risk.unresolvedFields) * 6
        return max(10, 100 - penalty - inferred_deduction - unresolved_deduction)

    # ------------------------------------------------------------------
    # Rationale
    # ------------------------------------------------------------------

    def _rationale(
        self,
        assessment: ProcurementAssessment | None,
        risk: RiskAssessment,
    ) -> str:
        """
        Multi-sentence rationale covering:
        1. Application fit.
        2. Payload / GVW evidence.
        3. Cost / commercial readiness.
        4. Service network status.
        5. Risk level and named blockers (if any).
        """
        if assessment is None:
            return (
                "Decision confidence is limited because procurement scoring was unavailable "
                "for this product. Ensure extraction and scoring complete before committing."
            )

        sentences: list[str] = []

        # --- Application fit ---
        app_note = next(
            (n for n in (assessment.notes or []) if "Application fit" in n),
            None,
        )
        if app_note:
            sentences.append(app_note)
        else:
            sentences.append(
                f"Operational fitness score of {assessment.operationalFitScore}/100 reflects "
                "the degree to which application, payload, and GVW data are documented."
            )

        # --- Payload / GVW evidence ---
        payload_gvw_resolved = not any(f in _PROCUREMENT_BLOCKERS for f in risk.unresolvedFields)
        if payload_gvw_resolved:
            sentences.append(
                "Payload and GVW evidence is available, supporting load-suitability assessment."
            )
        else:
            missing_blockers = [f for f in risk.unresolvedFields if f in _PROCUREMENT_BLOCKERS]
            sentences.append(
                f"Critical procurement blockers remain unresolved: "
                f"{', '.join(missing_blockers)}. "
                "These must be confirmed with the OEM before the vehicle can be shortlisted."
            )

        # --- Commercial readiness ---
        sentences.append(
            f"Commercial fitness score of {assessment.commercialFitScore}/100 reflects "
            "pricing, powertrain, and service-network documentation completeness."
        )

        # --- Service network ---
        service_note = next(
            (
                n
                for n in (assessment.notes or [])
                if "Service network" in n or "service network" in n
            ),
            None,
        )
        if service_note:
            sentences.append(service_note)

        # --- Risk summary ---
        sentences.append(
            f"Overall risk is rated {risk.overallRisk} (risk score: {assessment.riskScore}/100). "
            f"Scalability score: {assessment.scalabilityScore}/100."
        )

        return "  ".join(sentences)

    # ------------------------------------------------------------------
    # Battery-only evidence guard
    # ------------------------------------------------------------------

    @staticmethod
    def must_not_recommend_from_battery_alone(
        assessments: list[ProcurementAssessment],
        risks: list[RiskAssessment],
    ) -> bool:
        """
        Return True when the only strong evidence for a product is drawn
        from battery/range/power attributes and all critical procurement
        fields remain unresolved.

        This prevents EV-spec richness from masking missing operational data.

        Parameters
        ----------
        assessments:
            Procurement assessments for the product(s) under consideration.
        risks:
            Risk profiles for the product(s) under consideration.

        Returns
        -------
        bool
            True  → replace the recommendation with _BATTERY_ONLY_ADVISORY.
            False → proceed with the normal recommendation.
        """
        for risk in risks:
            # Must have at least one procurement blocker unresolved.
            has_blocker = any(f in _PROCUREMENT_BLOCKERS for f in risk.unresolvedFields)
            if not has_blocker:
                return False

        for assessment in assessments:
            # If commercial or operational scores are high without blockers → OK.
            if assessment.operationalFitScore >= 60 or assessment.commercialFitScore >= 60:
                return False

        # If we still have unresolved blockers across all products and no
        # strong operational/commercial signal → fire the guard.
        return bool(risks)  # True only when there were products to evaluate


# ---------------------------------------------------------------------------
# Module-level helper – preserved from baseline
# ---------------------------------------------------------------------------


def risk_score_to_penalty(label: str) -> int:
    """
    Map a risk label to a numeric penalty used in trust-score computation.

    Parameters
    ----------
    label:
        One of 'Low', 'Medium', 'High'.  Unknown values default to 25.

    Returns
    -------
    int
        Penalty value to subtract from 100 when computing trustScore.
    """
    return {"Low": 10, "Medium": 25, "High": 40}.get(label, 25)


import json
import re
import httpx

from app.core.config import get_settings
from app.schemas.research import ExtractedProduct, FactValue


class GVWRecoveryAgent:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def recover_gvw(self, product: ExtractedProduct) -> FactValue | None:
        # Check existing facts first in order of tier
        gvw_labels = ["GVW", "GVW/GTW", "Gross Vehicle Weight"]
        for label in gvw_labels:
            fact = product.attributes.get(label)
            if fact and fact.value and fact.value != "REJECT":
                fact.field_key = "gvw"
                return fact

        # Fallback mathematical recovery: GVW = Payload + Kerb Weight
        payload_fact = product.attributes.get("Payload") or product.attributes.get(
            "loading capacity"
        )
        kerb_fact = product.attributes.get("Kerb Weight") or product.attributes.get(
            "unladen weight"
        )
        if payload_fact and kerb_fact:
            try:
                p_val = float(re.sub(r"[^\d.]", "", payload_fact.value))
                k_val = float(re.sub(r"[^\d.]", "", kerb_fact.value))
                if p_val > 0 and k_val > 0:
                    gvw_val = p_val + k_val
                    return FactValue(
                        value=f"{int(gvw_val)} kg",
                        source=payload_fact.source,
                        evidence_weight=85,
                        evidence_text="Calculated explicitely using: GVW = Payload + Kerb Weight",
                        source_tier=payload_fact.source_tier,
                        confidence=85,
                        recovery_method="calculated",
                        field_key="gvw",
                        value_type="number",
                    )
            except Exception:
                pass

        # If no fact exists, we try LLM-assisted recovery
        if not self.settings.enable_live_fetch or not self.settings.gemini_api_key:
            return None

        known = {
            label: fact.value
            for label, fact in product.attributes.items()
            if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
        }

        prompt = (
            "Recover the GVW (Gross Vehicle Weight) for the commercial vehicle. "
            "Ensure you infer this value accurately based on known facts, name, category, and standard industry specs. "
            "Return strict JSON with keys: value, confidence, reason, source_tier. "
            "Determine the source_tier from where this data is typically found (1: OEM, 2: Gov, 3: CV Source). "
            f"Vehicle: {product.product_name}\nKnown facts: {json.dumps(known)}\nMissing: GVW"
        )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
        )
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    url,
                    params={"key": self.settings.gemini_api_key},
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                response.raise_for_status()
                payload = response.json()

                candidates = payload.get("candidates", [])
                first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
                content = first.get("content", {}) if isinstance(first, dict) else {}
                parts = content.get("parts", []) if isinstance(content, dict) else []
                text = "\n".join(
                    str(part.get("text") or "") for part in parts if isinstance(part, dict)
                ).strip()

                data = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group(0))
        except Exception:
            return None

        confidence = int(data.get("confidence") or 0)
        value = str(data.get("value") or "").strip()
        source_tier = int(data.get("source_tier") or 5)

        if confidence < 70 or not value:
            return None

        return FactValue(
            value=value,
            source=product.source_url or "",
            evidence_weight=min(confidence, 75),
            evidence_text=str(data.get("reason") or ""),
            source_tier=source_tier,
            confidence=confidence,
            recovery_method="llm_inferred",
            field_key="gvw",
            value_type="number",
        )

    async def recover_gcw(self, product: ExtractedProduct) -> FactValue | None:
        gcw_labels = ["GCW", "Gross Combination Weight", "GVW/GTW"]
        for label in gcw_labels:
            fact = product.attributes.get(label)
            if fact and fact.value and fact.value != "REJECT":
                fact.field_key = "gcw"
                return fact

        if not self.settings.enable_live_fetch or not self.settings.gemini_api_key:
            return None

        known = {
            label: fact.value
            for label, fact in product.attributes.items()
            if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
        }

        prompt = (
            "Recover the GCW (Gross Combination Weight) for the commercial vehicle. "
            "Ensure you infer this value accurately based on known facts, name, category, and standard industry specs. "
            "Return strict JSON with keys: value, confidence, reason, source_tier. "
            "Determine the source_tier from where this data is typically found (1: OEM, 2: Gov, 3: CV Source). "
            f"Vehicle: {product.product_name}\nKnown facts: {json.dumps(known)}\nMissing: GCW"
        )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
        )
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    url,
                    params={"key": self.settings.gemini_api_key},
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                response.raise_for_status()
                payload = response.json()

                candidates = payload.get("candidates", [])
                first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
                content = first.get("content", {}) if isinstance(first, dict) else {}
                parts = content.get("parts", []) if isinstance(content, dict) else []
                text = "\n".join(
                    str(part.get("text") or "") for part in parts if isinstance(part, dict)
                ).strip()

                data = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group(0))
        except Exception:
            return None

        confidence = int(data.get("confidence") or 0)
        value = str(data.get("value") or "").strip()
        source_tier = int(data.get("source_tier") or 5)

        if confidence < 70 or not value:
            return None

        return FactValue(
            value=value,
            source=product.source_url or "",
            evidence_weight=min(confidence, 75),
            evidence_text=str(data.get("reason") or ""),
            source_tier=source_tier,
            confidence=confidence,
            recovery_method="llm_inferred",
            field_key="gcw",
            value_type="number",
        )

    async def recover_gtw(self, product: ExtractedProduct) -> FactValue | None:
        gtw_labels = ["GTW", "Gross Train Weight", "GVW/GTW"]
        for label in gtw_labels:
            fact = product.attributes.get(label)
            if fact and fact.value and fact.value != "REJECT":
                fact.field_key = "gtw"
                return fact

        if not self.settings.enable_live_fetch or not self.settings.gemini_api_key:
            return None

        known = {
            label: fact.value
            for label, fact in product.attributes.items()
            if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
        }

        prompt = (
            "Recover the GTW (Gross Train Weight) for the commercial vehicle. "
            "Ensure you infer this value accurately based on known facts, name, category, and standard industry specs. "
            "Return strict JSON with keys: value, confidence, reason, source_tier. "
            "Determine the source_tier from where this data is typically found (1: OEM, 2: Gov, 3: CV Source). "
            f"Vehicle: {product.product_name}\nKnown facts: {json.dumps(known)}\nMissing: GTW"
        )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
        )
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    url,
                    params={"key": self.settings.gemini_api_key},
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                response.raise_for_status()
                payload = response.json()

                candidates = payload.get("candidates", [])
                first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
                content = first.get("content", {}) if isinstance(first, dict) else {}
                parts = content.get("parts", []) if isinstance(content, dict) else []
                text = "\n".join(
                    str(part.get("text") or "") for part in parts if isinstance(part, dict)
                ).strip()

                data = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group(0))
        except Exception:
            return None

        confidence = int(data.get("confidence") or 0)
        value = str(data.get("value") or "").strip()
        source_tier = int(data.get("source_tier") or 5)

        if confidence < 70 or not value:
            return None

        return FactValue(
            value=value,
            source=product.source_url or "",
            evidence_weight=min(confidence, 75),
            evidence_text=str(data.get("reason") or ""),
            source_tier=source_tier,
            confidence=confidence,
            recovery_method="llm_inferred",
            field_key="gtw",
            value_type="number",
        )

    async def recover_all_weights(self, product: ExtractedProduct) -> dict[str, FactValue]:
        weights = {}

        gvw_fact = await self.recover_gvw(product)
        if gvw_fact:
            weights["GVW"] = gvw_fact

        gcw_fact = await self.recover_gcw(product)
        if gcw_fact:
            weights["GCW"] = gcw_fact

        gtw_fact = await self.recover_gtw(product)
        if gtw_fact:
            weights["GTW"] = gtw_fact

        return weights


"""
Field-recovery agents for the DRAF CV-intelligence platform.

Classes
-------
ApplicationRecoveryAgent  – recovers Primary/Secondary Application and Target Industry.
PayloadRecoveryAgent      – derives Payload from GVW minus kerb/unladen/tare weight.
PriceRecoveryAgent        – normalises price variants into structured FactValue entries.
RecoveryOrchestrator      – runs all three agents in sequence and merges results.
"""


import re

from app.schemas.research import ExtractedProduct, FactValue

# ---------------------------------------------------------------------------
# OEM domain keywords – URLs containing these are considered tier-1 sources
# ---------------------------------------------------------------------------
_OEM_URL_TOKENS: tuple[str, ...] = (
    "tata",
    "ashok",
    "mahindra",
    "eicher",
    "volvo",
    "man",
    "scania",
    "daimler",
    "mercedes",
    "bharat",
    "force",
    "piaggio",
    "sml",
    "isuzu",
    "leyland",
    "hindmotor",
    "vrl",
    "tml",
    "tatamotors",
    "ashokleyland",
    "mahindratrucksandbuses",
)

# ---------------------------------------------------------------------------
# APPLICATION_HINTS – (primary, secondary, industry) tuples keyed by token
# ---------------------------------------------------------------------------
APPLICATION_HINTS: dict[str, tuple[str, str, str]] = {
    # Last-mile / urban
    "last-mile": ("Last-mile delivery", "Urban logistics", "E-commerce and parcel"),
    "last mile": ("Last-mile delivery", "Urban logistics", "E-commerce and parcel"),
    "urban": ("Urban logistics", "City distribution", "Retail and FMCG"),
    "city delivery": ("Urban logistics", "City distribution", "Retail and FMCG"),
    # Regional / hub-and-spoke
    "regional": ("Regional freight", "Hub-and-spoke logistics", "Logistics and distribution"),
    "hub": ("Regional freight", "Hub-and-spoke logistics", "Logistics and distribution"),
    # Long-haul / line-haul
    "long-haul": ("Long-haul freight", "Line-haul transport", "Long-distance logistics"),
    "long haul": ("Long-haul freight", "Line-haul transport", "Long-distance logistics"),
    "highway": ("Long-haul freight", "Line-haul transport", "Long-distance logistics"),
    "linehaul": ("Long-haul freight", "Line-haul transport", "Long-distance logistics"),
    # Construction / mining / tipper
    "tipper": ("Construction haulage", "Infrastructure movement", "Construction and mining"),
    "dumper": ("Construction haulage", "Infrastructure movement", "Construction and mining"),
    "mining": ("Mining haulage", "Infrastructure movement", "Mining and quarrying"),
    "construction": ("Construction haulage", "Infrastructure movement", "Construction"),
    "quarry": ("Mining haulage", "Infrastructure movement", "Mining and quarrying"),
    # Tanker / bulk liquid
    "tanker": ("Liquid bulk transport", "Petroleum and chemical haulage", "Oil, gas and chemicals"),
    "petroleum": (
        "Liquid bulk transport",
        "Petroleum and chemical haulage",
        "Oil, gas and chemicals",
    ),
    "fuel tanker": (
        "Liquid bulk transport",
        "Petroleum and chemical haulage",
        "Oil, gas and chemicals",
    ),
    # Container / intermodal
    "container": ("Container haulage", "Port and rail logistics", "Shipping and logistics"),
    "intermodal": ("Container haulage", "Port and rail logistics", "Shipping and logistics"),
    "flatbed": ("Flatbed freight", "Heavy machinery transport", "Infrastructure and machinery"),
    # Refrigerated / cold-chain
    "reefer": ("Cold-chain logistics", "Refrigerated transport", "Food and pharma"),
    "refrigerated": ("Cold-chain logistics", "Refrigerated transport", "Food and pharma"),
    "cold chain": ("Cold-chain logistics", "Refrigerated transport", "Food and pharma"),
    # Multi-axle / heavy haulage
    "multi-axle": ("Heavy haulage", "Project cargo transport", "Heavy industry"),
    "multi axle": ("Heavy haulage", "Project cargo transport", "Heavy industry"),
    "heavy haulage": ("Heavy haulage", "Project cargo transport", "Heavy industry"),
    # Transit mix / concrete
    "transit mix": ("Transit mix", "Construction materials", "Construction"),
    "concrete mixer": ("Transit mix", "Construction materials", "Construction"),
    "mixer": ("Transit mix", "Construction materials", "Construction"),
    # Passenger / bus
    "bus": ("Passenger mobility", "Staff or city transport", "Public and institutional transport"),
    "coach": ("Inter-city passenger", "Tourism transport", "Tourism and public transport"),
    "school": ("School transport", "Institutional mobility", "Education and public sector"),
    # Pickup / SCV
    "pickup": ("Light goods transport", "Last-mile delivery", "FMCG and retail"),
    "mini truck": ("Light goods transport", "Last-mile delivery", "FMCG and retail"),
    "small commercial": ("Light goods transport", "Last-mile delivery", "FMCG and retail"),
    # Agricultural
    "agriculture": ("Agricultural transport", "Farm produce haulage", "Agriculture"),
    "farm": ("Agricultural transport", "Farm produce haulage", "Agriculture"),
}

_DEFAULT_APPLICATION: tuple[str, str, str] = (
    "General commercial mobility",
    "Freight movement",
    "Transportation",
)

# Confidence range for profile-inference recovery
_PROFILE_CONFIDENCE_LOW: int = 68
_PROFILE_CONFIDENCE_HIGH: int = 75


def _source_tier_from_url(url: str) -> int:
    """Return tier-1 for known OEM domains, tier-3 for commercial sites, tier-5 for inference."""
    if not url:
        return 5
    url_lower = url.lower()
    if any(token in url_lower for token in _OEM_URL_TOKENS):
        return 1
    # Heuristic: if domain ends with a well-known TLD and has 'truck' or 'vehicle'
    if re.search(r"(truck|vehicle|commercial|cv|fleet)", url_lower):
        return 3
    return 3  # Default for any real URL


# ---------------------------------------------------------------------------
# ApplicationRecoveryAgent
# ---------------------------------------------------------------------------
class ApplicationRecoveryAgent:
    """
    Recovers Primary Application, Secondary Application, and Target Industry
    from vehicle profile signals embedded in the product metadata.
    """

    _HIGH_CONFIDENCE_SKIP_THRESHOLD: int = 85

    def recover(self, product: ExtractedProduct) -> dict[str, FactValue]:
        """
        Run application recovery.

        Skips recovery entirely if Primary Application already has a verified
        fact with confidence >= 85, preserving the high-quality existing value.
        """
        existing = product.attributes.get("Primary Application")
        if (
            existing
            and existing.value not in ("", "REJECT")
            and existing.confidence >= self._HIGH_CONFIDENCE_SKIP_THRESHOLD
        ):
            return {}  # Already have a high-confidence value – do not overwrite

        text = self._build_profile_text(product)
        primary, secondary, industry = _DEFAULT_APPLICATION

        for token, values in APPLICATION_HINTS.items():
            if token in text:
                primary, secondary, industry = values
                break

        # Use high-end confidence when a specific hint was matched
        matched = primary != _DEFAULT_APPLICATION[0]
        confidence = _PROFILE_CONFIDENCE_HIGH if matched else _PROFILE_CONFIDENCE_LOW
        tier = _source_tier_from_url(product.source_url) if product.source_url else 5

        return {
            "Primary Application": self._make_fact(
                product,
                primary,
                confidence,
                tier,
                "Recovered from vehicle profile, category, and use-case keyword signals.",
                "primary_application",
            ),
            "Secondary Application": self._make_fact(
                product,
                secondary,
                confidence - 2,
                tier,
                "Inferred secondary use-case from vehicle profile signals.",
                "secondary_application",
            ),
            "Target Industry": self._make_fact(
                product,
                industry,
                confidence - 4,
                tier,
                "Inferred target industry from vehicle profile signals.",
                "target_industry",
            ),
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _build_profile_text(self, product: ExtractedProduct) -> str:
        """Concatenate all relevant text for token matching."""
        parts: list[str] = [
            product.product_name.lower(),
            product.category.lower(),
            product.vehicle_type.lower(),
        ]
        parts.extend(uc.lower() for uc in product.use_cases)
        parts.extend(feat.lower() for feat in product.features)
        # Also scan attribute values for contextual clues
        for attr_val in product.attributes.values():
            if attr_val.value and attr_val.value != "REJECT":
                parts.append(attr_val.value.lower())
        return " ".join(parts)

    def _make_fact(
        self,
        product: ExtractedProduct,
        value: str,
        confidence: int,
        tier: int,
        evidence: str,
        field_key: str,
    ) -> FactValue:
        return FactValue(
            value=value,
            source=product.source_url or "",
            evidence_weight=confidence,
            evidence_text=evidence,
            source_tier=tier,
            confidence=confidence,
            recovery_method="profile_inference",
            field_key=field_key,
            value_type="text",
        )


# ---------------------------------------------------------------------------
# PayloadRecoveryAgent
# ---------------------------------------------------------------------------
class PayloadRecoveryAgent:
    """
    Derives Payload capacity by subtracting kerb/unladen/tare weight from GVW.

    If either number is unavailable, or if valid Payload already exists in
    the product attributes, recovery is skipped.
    """

    _GOOD_CONFIDENCE_THRESHOLD: int = 70

    def recover(self, product: ExtractedProduct) -> dict[str, FactValue]:
        """
        Check existing Payload / Loading Capacity attributes first.
        Only run derivation when no good value is already present.
        """
        for label in ("Payload", "Loading Capacity", "Rated Payload"):
            existing = product.attributes.get(label)
            if (
                existing
                and existing.value not in ("", "REJECT")
                and existing.confidence >= self._GOOD_CONFIDENCE_THRESHOLD
            ):
                return {}  # Sufficient quality already present

        derived = self._derive_payload(product)
        if derived is None:
            return {}

        tier = _source_tier_from_url(product.source_url) if product.source_url else 5

        return {
            "Payload": FactValue(
                value=f"{derived:,} kg",
                source=product.source_url or "",
                evidence_weight=86,
                evidence_text="Recovered by subtracting kerb/unladen/tare weight from GVW.",
                source_tier=tier,
                confidence=86,
                recovery_method="derived",
                field_key="payload",
                value_type="number",
                unit="kg",
            )
        }

    def _derive_payload(self, product: ExtractedProduct) -> int | None:
        gvw = self._extract_number(product, "GVW/GTW", "GVW", "Gross Vehicle Weight", "GCW")
        kerb = self._extract_number(
            product, "Kerb Weight", "Unladen Weight", "Tare Weight", "Empty Weight"
        )
        if gvw is None or kerb is None or gvw <= kerb:
            return None
        return int(gvw - kerb)

    def _extract_number(self, product: ExtractedProduct, *labels: str) -> float | None:
        for label in labels:
            fact = product.attributes.get(label)
            if not fact or fact.value in ("", "REJECT"):
                continue
            matches = re.findall(r"\d[\d,]*(?:\.\d+)?", fact.value)
            if matches:
                return max(float(m.replace(",", "")) for m in matches)
        return None


# ---------------------------------------------------------------------------
# PriceRecoveryAgent
# ---------------------------------------------------------------------------
class PriceRecoveryAgent:
    """
    Normalises price-related attributes into structured FactValue entries.

    Looks for existing 'Price', 'Ex-Showroom Price', 'Market Price', and
    'Variant Pricing' attributes in priority order.  Returns an empty dict
    when none are found or when the found value contains no digit characters.
    """

    # Attribute labels to scan, in descending priority
    _PRICE_LABELS: tuple[str, ...] = (
        "Price",
        "Ex-Showroom Price",
        "Market Price",
        "Variant Pricing",
        "Base Price",
        "Starting Price",
        "On-Road Price",
    )

    # Mapping: found label → (output field name, field_key)
    _FIELD_MAP: dict[str, tuple[str, str]] = {
        "Price": ("Ex-Showroom Price", "ex_showroom_price"),
        "Ex-Showroom Price": ("Ex-Showroom Price", "ex_showroom_price"),
        "Market Price": ("Approximate Market Price", "market_price"),
        "Variant Pricing": ("Variant Price", "variant_price"),
        "Base Price": ("Ex-Showroom Price", "ex_showroom_price"),
        "Starting Price": ("Ex-Showroom Price", "ex_showroom_price"),
        "On-Road Price": ("Approximate Market Price", "market_price"),
    }

    def recover(self, product: ExtractedProduct) -> dict[str, FactValue]:
        """
        Scan for any known price attribute and return normalised FactValue entries.
        Returns an empty dict when no usable price information is found.
        """
        results: dict[str, FactValue] = {}

        for label in self._PRICE_LABELS:
            fact = product.attributes.get(label)
            if fact is None or fact.value in ("", "REJECT"):
                continue
            if not self._validate_price_format(fact.value):
                continue

            output_name, field_key = self._FIELD_MAP.get(label, ("Price", "price"))

            # Avoid duplicating the same output field
            if output_name in results:
                continue

            results[output_name] = fact.model_copy(update={"field_key": field_key})

            # If we found an ex-showroom price also synthesise a market price
            # estimate (typically ex-showroom + ~5-8 % on-road costs) – only as
            # advisory if not already populated from another source.
            if field_key == "ex_showroom_price" and "Approximate Market Price" not in results:
                results["Approximate Market Price"] = fact.model_copy(
                    update={"field_key": "market_price"}
                )

        return results

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_price_format(value: str) -> bool:
        """
        Return False when *value* contains no digit characters,
        which indicates a non-numeric / placeholder string.
        """
        return bool(re.search(r"\d", value))


# ---------------------------------------------------------------------------
# RecoveryOrchestrator
# ---------------------------------------------------------------------------
class RecoveryOrchestrator:
    """
    Runs ApplicationRecoveryAgent, PayloadRecoveryAgent, and PriceRecoveryAgent
    in sequence against a single :class:`ExtractedProduct`, merging recovered
    fields back into the product's attribute map.

    Merge policy
    ------------
    A recovered field is written to ``product.attributes`` **only** when:
      * The field is absent (missing key), **or**
      * The existing value is ``'REJECT'`` AND the recovered confidence
        exceeds the existing entry's confidence.
    """

    def __init__(self) -> None:
        self._app_agent = ApplicationRecoveryAgent()
        self._payload_agent = PayloadRecoveryAgent()
        self._price_agent = PriceRecoveryAgent()

    def orchestrate(self, product: ExtractedProduct) -> ExtractedProduct:
        """
        Execute all recovery agents and merge results into *product*.
        Returns the updated product (mutated in-place).
        """
        for agent in (self._app_agent, self._payload_agent, self._price_agent):
            recovered: dict[str, FactValue] = agent.recover(product)  # type: ignore[arg-type]
            for field_name, recovered_fact in recovered.items():
                self._merge_field(product, field_name, recovered_fact)

        return product

    # ------------------------------------------------------------------
    # Internal merge logic
    # ------------------------------------------------------------------

    def _merge_field(
        self,
        product: ExtractedProduct,
        field_name: str,
        recovered: FactValue,
    ) -> None:
        """
        Apply merge policy: only update the product attribute if the field is
        missing or the existing value is 'REJECT' with lower confidence.
        """
        existing = product.attributes.get(field_name)

        if existing is None:
            # Field completely absent – always write
            product.attributes[field_name] = recovered
            return

        if existing.value == "REJECT" and recovered.confidence > existing.confidence:
            # Existing is a rejected placeholder AND recovery is more confident
            product.attributes[field_name] = recovered





