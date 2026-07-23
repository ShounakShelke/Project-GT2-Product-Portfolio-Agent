# validity_tester.py

**Path:** `apps\backend\app\utils\validity_tester.py`

## Imports
- `__future__`
- `re`
- `logging`
- `dataclasses`
- `enum`
- `typing`
- `app.schemas.research`

## Classes
- `ValidityStatus`
- `ValidityIssue`
- `ValidityReport`
- `ValidityTester`

## Functions
- `passed`
- `has_warnings`
- `test`
- `test_batch`
- `_check_placeholders`
- `_check_gvw_payload_consistency`
- `_check_bev_range_numeric`
- `_check_evidence_weights`
- `_is_ev_bus`
- `_extract_number`

## Source Code
```python
"""
validity_tester.py
------------------
Phase 10.2 — Production-grade validity and consistency tester for DRAF.

Checks performed:
  1. GVW / Payload consistency  (Payload < GVW, with EV-Bus tolerance)
  2. Numeric Range guard for BEVs
  3. Lazy / placeholder value detection
  4. Evidence-weight floor enforcement

EV Bus tolerance rationale
--------------------------
Electric transit buses carry heavy traction-battery packs (often 200–600 kg
above an equivalent diesel chassis). This shifts the Kerb Weight upward and
therefore compresses the calculated Payload vs GVW headroom. The standard
Payload < GVW rule is preserved, but a +15 % GVW tolerance band is applied
before raising a VALUE_CONFLICT so that heavy EV buses are not falsely
flagged.
"""

from __future__ import annotations

import re
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from app.schemas.research import ExtractedProduct, FactValue

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Strings that indicate a placeholder — not real data.
LAZY_PLACEHOLDERS: frozenset[str] = frozenset(
    {
        "specification available",
        "specifications available",
        "not publicly available",
        "not available",
        "n/a",
        "na",
        "unknown",
        "tbd",
        "to be confirmed",
        "to be announced",
        "contact dealer",
        "contact oem",
        "on request",
        "upon request",
        "varies",
        "see website",
    }
)

# Tokens that identify an electric / BEV powertrain
BEV_TOKENS: frozenset[str] = frozenset(
    {"electric", "bev", "battery electric", "ev", "zero emission", "battery"}
)

# Categories that receive the EV-Bus GVW tolerance margin
EV_BUS_CATEGORIES: frozenset[str] = frozenset({"bus", "ev", "electric bus"})

# Tolerance multiplier for EV buses: GVW is treated as if it were 15% higher
# when checking Payload < GVW consistency.
EV_BUS_GVW_TOLERANCE: float = 1.15

# Minimum evidence weight for a fact to pass validity without a warning.
MIN_EVIDENCE_WEIGHT: int = 50

# Regex: numeric value pattern (digits, optional comma separators, optional decimal)
_NUMERIC_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


# ---------------------------------------------------------------------------
# Result types
# ---------------------------------------------------------------------------


class ValidityStatus(str, Enum):
    OK = "OK"
    WARNING = "WARNING"
    VALUE_CONFLICT = "VALUE_CONFLICT"
    PLACEHOLDER = "PLACEHOLDER"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    MISSING_NUMERIC = "MISSING_NUMERIC"


@dataclass
class ValidityIssue:
    field: str
    status: ValidityStatus
    message: str


@dataclass
class ValidityReport:
    product_name: str
    issues: list[ValidityIssue] = field(default_factory=list)
    is_ev_bus: bool = False

    @property
    def passed(self) -> bool:
        return not any(
            i.status in (ValidityStatus.VALUE_CONFLICT, ValidityStatus.PLACEHOLDER)
            for i in self.issues
        )

    @property
    def has_warnings(self) -> bool:
        return any(i.status == ValidityStatus.WARNING for i in self.issues)


# ---------------------------------------------------------------------------
# Core tester
# ---------------------------------------------------------------------------


class ValidityTester:
    """
    Runs a suite of validity checks against one ExtractedProduct.

    Usage::

        tester = ValidityTester()
        report = tester.test(product)
        if not report.passed:
            ...
    """

    def test(self, product: ExtractedProduct) -> ValidityReport:
        """Run all validity checks and return a ValidityReport."""
        is_ev_bus = self._is_ev_bus(product)
        report = ValidityReport(product_name=product.product_name, is_ev_bus=is_ev_bus)

        self._check_placeholders(product, report)
        self._check_gvw_payload_consistency(product, report, is_ev_bus)
        self._check_bev_range_numeric(product, report)
        self._check_evidence_weights(product, report)

        if report.issues:
            statuses = [i.status.value for i in report.issues]
            logger.info(
                "ValidityTester [%s] → %d issue(s): %s",
                product.product_name,
                len(report.issues),
                ", ".join(statuses),
            )
        else:
            logger.debug("ValidityTester [%s] → OK", product.product_name)

        return report

    def test_batch(self, products: list[ExtractedProduct]) -> list[ValidityReport]:
        """Run validity checks on a list of products."""
        return [self.test(p) for p in products]

    # ------------------------------------------------------------------
    # Check 1 — Lazy placeholder detection
    # ------------------------------------------------------------------

    def _check_placeholders(self, product: ExtractedProduct, report: ValidityReport) -> None:
        """Flag any attribute whose value is a known lazy placeholder string."""
        for label, fact in product.attributes.items():
            if not isinstance(fact, FactValue) or not fact.value:
                continue
            normalised = fact.value.strip().lower()
            # Check exact match first, then substring match for longer phrases
            is_placeholder = normalised in LAZY_PLACEHOLDERS or any(
                ph in normalised for ph in LAZY_PLACEHOLDERS if len(ph) > 5
            )
            if is_placeholder:
                report.issues.append(
                    ValidityIssue(
                        field=label,
                        status=ValidityStatus.PLACEHOLDER,
                        message=(
                            f"Field '{label}' contains a lazy placeholder: "
                            f"'{fact.value}'. Must be replaced with real data."
                        ),
                    )
                )

    # ------------------------------------------------------------------
    # Check 2 — GVW / Payload consistency with EV-Bus tolerance
    # ------------------------------------------------------------------

    def _check_gvw_payload_consistency(
        self,
        product: ExtractedProduct,
        report: ValidityReport,
        is_ev_bus: bool,
    ) -> None:
        """
        Verify Payload < GVW.

        For EV buses, GVW is multiplied by EV_BUS_GVW_TOLERANCE before
        comparison to account for heavy battery packs.
        """
        gvw = self._extract_number(product, "GVW", "GVW/GTW", "Gross Vehicle Weight")
        payload = self._extract_number(product, "Payload", "Loading Capacity")

        if gvw is None or payload is None:
            return  # Cannot validate without both values

        effective_gvw = gvw * EV_BUS_GVW_TOLERANCE if is_ev_bus else gvw

        if payload >= effective_gvw:
            tolerance_note = (
                f" (EV-Bus tolerance applied: effective GVW = {effective_gvw:,.0f} kg, "
                f"raw GVW = {gvw:,.0f} kg)"
                if is_ev_bus
                else ""
            )
            report.issues.append(
                ValidityIssue(
                    field="Payload/GVW",
                    status=ValidityStatus.VALUE_CONFLICT,
                    message=(
                        f"Payload ({payload:,.0f} kg) ≥ GVW ({gvw:,.0f} kg) — "
                        f"physically impossible.{tolerance_note} "
                        "Verify source data or re-run recovery."
                    ),
                )
            )
        elif payload > gvw * 0.80:
            # Soft warning: payload is >80% of GVW (unusual but not impossible)
            report.issues.append(
                ValidityIssue(
                    field="Payload/GVW",
                    status=ValidityStatus.WARNING,
                    message=(
                        f"Payload ({payload:,.0f} kg) is >80 % of GVW ({gvw:,.0f} kg). "
                        "Unusually high ratio — confirm with OEM."
                    ),
                )
            )

    # ------------------------------------------------------------------
    # Check 3 — BEV Range must contain a numeric value
    # ------------------------------------------------------------------

    def _check_bev_range_numeric(self, product: ExtractedProduct, report: ValidityReport) -> None:
        """
        For Battery Electric Vehicles, the Range field MUST contain a
        numeric value (e.g. '250 km'). Pure text descriptions are rejected.
        """
        powertrain = product.attributes.get("Powertrain")
        is_bev = False
        if powertrain and isinstance(powertrain, FactValue) and powertrain.value:
            pt_lower = powertrain.value.lower()
            is_bev = any(tok in pt_lower for tok in BEV_TOKENS)

        # Also infer from product name / category
        profile = f"{product.product_name} {product.category} {product.vehicle_type}".lower()
        if any(tok in profile for tok in BEV_TOKENS):
            is_bev = True

        if not is_bev:
            return

        range_fact = product.attributes.get("Range")
        if range_fact is None:
            return  # Absence handled elsewhere; not a numeric format issue

        if not isinstance(range_fact, FactValue) or not range_fact.value:
            return

        if not _NUMERIC_RE.search(range_fact.value):
            report.issues.append(
                ValidityIssue(
                    field="Range",
                    status=ValidityStatus.MISSING_NUMERIC,
                    message=(
                        f"BEV Range value '{range_fact.value}' contains no numeric data. "
                        "Must be a numeric estimate in km (e.g. '250 km'). "
                        "Force re-run through Tier 5 LLM with numeric constraint."
                    ),
                )
            )

    # ------------------------------------------------------------------
    # Check 4 — Evidence weight floor
    # ------------------------------------------------------------------

    def _check_evidence_weights(self, product: ExtractedProduct, report: ValidityReport) -> None:
        """Warn when a critical field has very low evidence weight."""
        critical = {"GVW", "Payload", "Primary Application", "Price", "Range"}
        for label, fact in product.attributes.items():
            if label not in critical:
                continue
            if not isinstance(fact, FactValue):
                continue
            if fact.value in ("", "REJECT", None):
                continue
            if fact.evidence_weight < MIN_EVIDENCE_WEIGHT:
                report.issues.append(
                    ValidityIssue(
                        field=label,
                        status=ValidityStatus.LOW_CONFIDENCE,
                        message=(
                            f"Field '{label}' has evidence weight {fact.evidence_weight} "
                            f"(minimum: {MIN_EVIDENCE_WEIGHT}). Consider re-ingesting "
                            "from a higher-tier source."
                        ),
                    )
                )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _is_ev_bus(self, product: ExtractedProduct) -> bool:
        """
        Return True if this product is an electric bus.

        Matches if:
        - Category or vehicle_type contains 'bus' (case-insensitive), AND
        - Powertrain, name, category, or vehicle_type contains a BEV token.
        """
        cat = (product.category or "").lower()
        vtype = (product.vehicle_type or "").lower()
        name = (product.product_name or "").lower()

        is_bus = "bus" in cat or "bus" in vtype or "coach" in cat

        powertrain_fact = product.attributes.get("Powertrain")
        pt_value = ""
        if powertrain_fact and isinstance(powertrain_fact, FactValue):
            pt_value = (powertrain_fact.value or "").lower()

        profile = f"{cat} {vtype} {name} {pt_value}"
        is_electric = any(tok in profile for tok in BEV_TOKENS)

        # Also check if category is explicitly in EV_BUS_CATEGORIES
        cat_match = any(ec in cat for ec in EV_BUS_CATEGORIES)

        return is_bus and (is_electric or cat_match)

    @staticmethod
    def _extract_number(product: ExtractedProduct, *labels: str) -> Optional[float]:
        """
        Try each label in order; return the largest numeric value found, or None.
        """
        for label in labels:
            fact = product.attributes.get(label)
            if not fact or not isinstance(fact, FactValue):
                continue
            if not fact.value or fact.value in ("", "REJECT"):
                continue
            matches = _NUMERIC_RE.findall(fact.value)
            if matches:
                try:
                    return max(float(m.replace(",", "")) for m in matches)
                except ValueError:
                    continue
        return None

```
