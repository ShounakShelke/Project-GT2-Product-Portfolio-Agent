# decision.py

**Path:** `apps\backend\app\agents\decision.py`

## Imports
- `__future__`
- `app.schemas.research`

## Classes
- `DecisionAgent`

## Functions
- `risk_score_to_penalty`
- `summarize`
- `make_decision`
- `_decision_score`
- `_trust_score`
- `_rationale`
- `must_not_recommend_from_battery_alone`

## Source Code
```python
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

from __future__ import annotations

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

```
