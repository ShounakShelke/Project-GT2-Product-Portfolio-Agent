# procurement_analysis.py

**Path:** `apps\backend\app\agents\procurement_analysis.py`

## Imports
- `__future__`
- `app.schemas.research`

## Classes
- `ProcurementAnalysisAgent`

## Functions
- `assess`
- `_operational_score`
- `_commercial_score`
- `_scalability_score`
- `_risk_score`
- `_has_value`
- `_missing_critical_fields`
- `_inferred_fields`
- `_build_notes`

## Source Code
```python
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

from __future__ import annotations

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

```
