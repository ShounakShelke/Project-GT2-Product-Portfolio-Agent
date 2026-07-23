# recovery.py

**Path:** `apps\backend\app\agents\recovery.py`

## Imports
- `__future__`
- `re`
- `app.schemas.research`

## Classes
- `ApplicationRecoveryAgent`
- `PayloadRecoveryAgent`
- `PriceRecoveryAgent`
- `RecoveryOrchestrator`

## Functions
- `_source_tier_from_url`
- `recover`
- `_build_profile_text`
- `_make_fact`
- `recover`
- `_derive_payload`
- `_extract_number`
- `recover`
- `_validate_price_format`
- `__init__`
- `orchestrate`
- `_merge_field`

## Source Code
```python
"""
Field-recovery agents for the DRAF CV-intelligence platform.

Classes
-------
ApplicationRecoveryAgent  – recovers Primary/Secondary Application and Target Industry.
PayloadRecoveryAgent      – derives Payload from GVW minus kerb/unladen/tare weight.
PriceRecoveryAgent        – normalises price variants into structured FactValue entries.
RecoveryOrchestrator      – runs all three agents in sequence and merges results.
"""

from __future__ import annotations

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

```
